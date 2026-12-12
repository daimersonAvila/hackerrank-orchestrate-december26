# Token usage and cost

Run that produced the submitted `output.csv`: the latest successful trace of each of the 500 planned requests (out of 500); resumed runs and cache replays included. Calls replayed from the response cache keep the token counts of the original call.

| Provider | Model | Model calls | of which replayed from cache | Input tokens | Cache-read tokens | Output tokens | Total tokens | Est. cost (USD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| openai | gemini-3.1-flash-lite | 786 | 344 | 2,615,550 | 581,882 | 456,438 | 3,653,870 | 0.0000 |
| openai | gemini-3.5-flash-lite | 309 | 166 | 1,250,359 | 3,887 | 59,258 | 1,313,504 | 0.0000 |
| **Total** | | 1095 | | 3,865,909 | 585,769 | 515,696 | 4,967,374 | 0.0000 |

- Requests in the run: 500
- Average model calls per request: 2.19
- Average tokens per request: 9,935
- Estimated total cost (USD): 0.0000
- Estimated cost per request (USD): 0.00000
- Prices: `pricing` in the model config (USD per million tokens); a free-tier model is priced at 0.
