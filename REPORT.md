# SynFutures V3 on Base: flash-loan price manipulation (21 December 2026)

Independent review from public data. Times are UTC. "Measured" means read from the chain by the script in this repository; "reported" means taken from a source in section 9.

## 1. Summary

On 21 December 2026 an attacker used two transactions, one second apart, to take **610,252.38 USDC** from two SynFutures V3 perpetual markets on Base.

In each one, the attacker borrowed a very large sum of USDC for the length of a single transaction, moved a market's internal price, and let a group of small accounts open positions. All positions then closed at **one price that was far from the market's own reference price**. Each small account put in 25,000 USDC and most took out about 45,500 to 46,200.

| | |
|---|---|
| Severity | Critical |
| Loss | 610,252.38 USDC (measured) |
| Class | Price manipulation with flash-loan capital |
| Attacker | `0x1cff623a8828038e7a57da40f07429705231d52d` |
| Attack contract | `0x14d5f0ced0bc40265eda6e2b5153bb6e34402798` |
| Official root cause | None found by 22 December |

## 2. The two transactions

All measured.

| | First | Second |
|---|---|---|
| Hash | `0xf489ddbfb77b787671ed698a72f978b278bf355f3929c14bbf8cf93e9711055a` | `0x1a29b79b716a692d4fd9758a6f01dc88395ad95059f4ea2d27f643c6f645f894` |
| Time | 16:46:02 | 16:46:03 |
| Market contract | `0xec6c44e704eb1932ec5fe1e4aba58db6fee71460` | `0x04d72fb4803b4e02f14971e5bd092375eb330749` |
| Reference price in events | 45,160.67 (BTC level) | 1,482.00 (ETH level) |
| Flash loan (USDC) | 116,546,952 | **168,377,478** |
| Direction of positions | Short | Long |
| Accounts depositing 25,000 USDC | 17 | 18 |
| Taken from the market contract (USDC) | 308,902.81 | 306,352.97 |
| Kept by the attacker (USDC) | 308,902.81 | 301,349.57 |

The reports we read mention only the first loan. The second was larger. The difference of 5,003.40 USDC in the second transaction stayed in the protocol's `Gate` contract, `0x208b443983d8bcc8578e9d86db23fba547071270`.

## 3. How it worked

These steps are taken from the trade events of the **first transaction**. The second mirrors them in the other direction.

1. **Lift the price.** A setup account made four tiny buys, less than 0.01 BTC together. The first filled at about 45,910 on average; after the fourth the market's price was 48,048. So little trading moving the price so far shows there was almost no liquidity.
2. **Add a wall of liquidity, then trade into it.** A liquidity event appears next, followed by two accounts opening shorts of 12,254 and 9,676 BTC. The price fell to 46,613.
3. **Let the small accounts in.** Seventeen accounts each opened a short of 7.3953 BTC at prices from 46,612.78 down to 46,605.
4. **Drop the price.** A sale of only 0.0094 BTC took the price to 43,812, again because the liquidity was not there.
5. **Close everything at one price.** All accounts closed at **43,825.3**, about 3% below the reference price of 45,160.67.

Each small account gained about 2,780 USDC per BTC on 7.3953 BTC, or roughly 20,500 USDC after fees (the last one gained 2,329). The two large accounts together lost about 9,768 USDC and the setup account 12,000. The gains came out of the market contract, which means other participants' money paid for them.

| Accounts, first transaction | Deposit | Withdrawal | Result |
|---|---:|---:|---:|
| Setup account | 12,000.00 | 0.00 | −12,000.00 |
| Large account 1 | 66,555,702.00 | 66,576,549.44 | +20,847.44 |
| Large account 2 | 45,662,858.62 | 45,632,243.35 | −30,615.27 |
| 17 small accounts | 425,000.00 | 755,670.64 | +330,670.64 |
| **Total** | | | **+308,902.81** |

## 4. Root cause

**Supported by the chain:** the market accepted trades and settled large positions at an internal price that a few thousandths of a BTC could move by several percent, all within one transaction. That price was about 3% from the reference price the contract itself reported.

**Not confirmed:** which rule in the contract should have stopped this. The implementation's source was not available on Sourcify, and SynFutures had not published an explanation when we checked. A limit on the gap between trading price and reference price may be missing, too wide or applied at the wrong step.

## 5. Findings

| # | Severity | Finding |
|---|---|---|
| 1 | Critical | Positions could be opened and closed in one transaction at a manipulated price |
| 2 | High | Closing prices about 3% from the reference price were accepted for positions worth hundreds of millions of dollars |
| 3 | High | Position size was not limited in relation to the market's real liquidity |
| 4 | Medium | The attack worked on two markets within a second, so no per-market protection could react |
| 5 | Medium | The implementation source could not be found on Sourcify, which makes outside review harder |

## 6. Where the money went

| Time | Amount (USDC) | To | Transaction |
|---|---:|---|---|
| 16:49:36 | 333,333.00 | `0x4cd00e387622c35bddb9b4c962c136462338bc31` | `0x3eff50c2a792dd7ab28f57d1fb2e8efc2ca24949891938d963c664dca6d6ea76` |
| 16:50:57 | 276,919.38 | `0x998d7c178a1f9607b47ea3a8e22426451b3ce707`, then onward through several contracts in the same transaction | `0xe21cb59164b8f7393854fc734ac2115f798a32c4df78435299c241194495566c` |

The two transfers equal the full profit. The second looks like a swap or bridge route; we did not trace what came out of it. Blockaid's public warning came at 17:08 (reported), 22 minutes after the attack.

## 7. Recommendations

1. Reject any trade or settlement whose price is further from the oracle price than a tight limit, and check this **after** the trade.
2. Do not let an account open and close in the same block, or settle such trades at the oracle price.
3. Limit open positions in proportion to the liquidity that has been in place for some time, not liquidity added in the same transaction.
4. Use a time-averaged price for margin and profit.
5. Pause a market automatically when its price moves more than a set amount within one block.
6. Publish and verify the implementation source.

## 8. Limits of this review

- Event fields were decoded from their layout, because no source was available. The "reference price" is our reading of one of them. The USDC flows do not depend on this reading.
- The market names (BTC, ETH) are inferred from price levels.
- We did not check whether the markets have been paused.
- No claim is made about who controls any address.

## 9. Sources

- KuCoin news, quoting Blockaid, <https://www.kucoin.com/news/flash/blockaid-discloses-attack-addresses-and-victim-contracts-in-synfuturesdefi-exploit>
- PANews, <https://www.panews.io/articles/01a29b0f-3689-7337-9721-b5ff0da084e8>
- TokenPost, <https://www.tokenpost.com/news/technology/79852>
- DefiLlama hacks list, <https://defillama.com/hacks>
- Base public nodes
