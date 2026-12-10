

import tiktoken
import re
import torch



class SimpleTokenizerV1:
    def __init__(self, vocab):
        # dictionary
        self.str_to_int = vocab            #1
        self.int_to_str = {i:s for s,i in vocab.items()}        #2

    def encode(self, text):         #3
        preprocessed = re.split(r'([,.?_!"()\']|--|\s)', text)
        preprocessed = [
            item.strip() for item in preprocessed if item.strip()
        ]

        preprocessed = [item if item in self.str_to_int
                        else "<|unk|>" for item in preprocessed]
        
        ids = [self.str_to_int[s] for s in preprocessed]
        return ids

    def decode(self, ids):         #4
        text = " ".join([self.int_to_str[i] for i in ids]) 

        text = re.sub(r'\s+([,.?!"()\'])', r'\1', text)    #5
        return text



from torch.utils.data import Dataset, DataLoader
class GPTDatasetV1(Dataset):
    def __init__(self, txt, tokenizer, max_length, stride):
        self.input_ids = []
        self.target_ids = []

        token_ids = tokenizer.encode(txt)    #1

        for i in range(0, len(token_ids) - max_length, stride):     #2
            input_chunk = token_ids[i:i + max_length]
            target_chunk = token_ids[i + 1: i + max_length + 1]
            self.input_ids.append(torch.tensor(input_chunk))
            self.target_ids.append(torch.tensor(target_chunk))

    def __len__(self):    #3
        return len(self.input_ids)

    def __getitem__(self, idx):         #4
        return self.input_ids[idx], self.target_ids[idx]

def softmax_naive(x):
    return torch.exp(x) / torch.exp(x).sum(dim=0)

def create_dataloader_v1(txt, batch_size=4, max_length=256,
                         stride=128, shuffle=True, drop_last=True,
                         num_workers=0):
    tokenizer = tiktoken.get_encoding("gpt2")                         #1
    dataset = GPTDatasetV1(txt, tokenizer, max_length, stride)   #2
    dataloader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        drop_last=drop_last,     #3
        num_workers=num_workers     #4
    )

    return dataloader


if __name__ == "__main__":
    with open("the-verdict.txt", "r", encoding="utf-8") as f:
        raw_text = f.read()

    preprocessed = re.split(r'([,.:;?_!"()\']|--|\s)', raw_text)
    preprocessed = [item for item in preprocessed if item.strip()]
    #print(preprocessed[:30])

    all_tokens = sorted(set(preprocessed))
    all_tokens.extend(["<|endoftext|>", "<|unk|>"])
    vocab_size = len(all_tokens)
    #print(vocab_size)

    #vocab = {token:integer for integer,token in enumerate(all_tokens)}

    #tokenizer = SimpleTokenizerV1(vocab)
    tokenizer = tiktoken.get_encoding("gpt2")

    enc_text: list[int] = tokenizer.encode(raw_text)
    enc_sample = enc_text[50:]

    context_size = 4
    x = enc_sample[:context_size]
    y = enc_sample[1:context_size+1]
    print(f"x: {x}")
    print(f"y:       {y}")

    for i in range(1, context_size+1):
        context = enc_sample[:i]
        desired = enc_sample[i]
        print(context, "--->", desired)

    with open("the-verdict.txt", "r", encoding="utf-8") as f:
        raw_text = f.read()

    dataloader = create_dataloader_v1(
        raw_text, batch_size=8, max_length=4, stride=4, shuffle=False)
    data_iter = iter(dataloader)      #1
    inputs, target = next(data_iter)
    print("Token IDs:\n", inputs)
    print("\nInputs shape:\n", inputs.shape)
    vocab_size = 50257
    output_dim = 256
    # create a tensor of shape (batch_size, context_length) with random integers
    token_embedding_layer = torch.nn.Embedding(vocab_size, output_dim)
    # match the input text to the embedding layer - the created random vectors
    token_embeddings = token_embedding_layer(inputs)
    print(token_embeddings.shape)
    # creating the POSitional embeddings
    context_length = 4
    pos_embedding_layer = torch.nn.Embedding(context_length, output_dim)
    # apply the positional embeddings to each position in the context
    pos_embeddings = pos_embedding_layer(torch.arange(context_length))
    print(pos_embeddings.shape)
    # combine token embeddings with positional embeddings
    input_embeddings = token_embeddings + pos_embeddings
    print(input_embeddings.shape)
    # chapter self attention
    print("\n\nChapter: Self Attention")
    import torch
    inputs = torch.tensor(
      [[0.43, 0.15, 0.89], # Your     (x^1)
       [0.55, 0.87, 0.66], # journey  (x^2)
       [0.57, 0.85, 0.64], # starts   (x^3)
       [0.22, 0.58, 0.33], # with     (x^4)
       [0.77, 0.25, 0.10], # one      (x^5)
       [0.05, 0.80, 0.55]] # step     (x^6)
    )
    # calculating the ettention weighting
    query = inputs[1]                            #1
    attn_scores_2 = torch.empty(inputs.shape[0])
    for i, x_i in enumerate(inputs):
        attn_scores_2[i] = torch.dot(x_i, query)
    print(attn_scores_2)

    # normalise it so that it sums up to 1
    attn_weights_2_naive = softmax_naive(attn_scores_2)
    print("Attention weights:", attn_weights_2_naive)
    print("Sum:", attn_weights_2_naive.sum())
    # compute the context vector as the weighted sum of input vectors
    query = inputs[1]         #1
    context_vec_2 = torch.zeros(query.shape)
    # for one input vector
    for i,x_i in enumerate(inputs):
        context_vec_2 += attn_weights_2_naive[i]*x_i
    print(context_vec_2)
    # for all input vectors
    attn_scores = torch.empty(6, 6)
    for i, x_i in enumerate(inputs):
        for j, x_j in enumerate(inputs):
            attn_scores[i, j] = torch.dot(x_i, x_j)
    print(attn_scores)
    attn_weights = torch.softmax(attn_scores, dim=-1)
    print(attn_weights)
    all_context_vecs = attn_weights @ inputs
    print(all_context_vecs)

    # self attention with trainable weights
    print("\n\nChapter: Self Attention with Trainable Weights")

    x_2 = inputs[1]     #1
    d_in = inputs.shape[1]      #2
    d_out = 2

    torch.manual_seed(123)
    W_query = torch.nn.Parameter(torch.rand(d_in, d_out), requires_grad=False)
    W_key   = torch.nn.Parameter(torch.rand(d_in, d_out), requires_grad=False)
    W_value = torch.nn.Parameter(torch.rand(d_in, d_out), requires_grad=False)

    keys = inputs @ W_key 
    values = inputs @ W_value
    query = inputs @ W_query
    print("keys.shape:", keys.shape)
    print("values.shape:", values.shape)

    keys_2 = keys[1] 
    query_2 = query[1]        #1
    attn_score_22 = query_2.dot(keys_2)
    print(attn_score_22)

    attn_scores_2 = query_2 @ keys.T       #1
    print(attn_scores_2)

    d_k = keys.shape[-1]
    attn_weights_2 = torch.softmax(attn_scores_2 / d_k**0.5, dim=-1)
    print(attn_weights_2)

    context_vec_2 = attn_weights_2 @ values
    print(context_vec_2)