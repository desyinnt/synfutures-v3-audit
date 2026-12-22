"""SynFutures V3: decode both attack receipts into trades, flash loans and net USDC."""
from common import *

USDC = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"
GATE = "0x208b443983d8bcc8578e9d86db23fba547071270"
TXS = ("0xf489ddbfb77b787671ed698a72f978b278bf355f3929c14bbf8cf93e9711055a",
       "0x1a29b79b716a692d4fd9758a6f01dc88395ad95059f4ea2d27f643c6f645f894")
TRADE, DEPOSIT, WITHDRAW = "0x4858d822", "0x5548c837", "0x9b1bfa7f"
FLASH = "0x" + keccak(b"FlashLoan(address,address,uint256)").hex()
out = []
for h in TXS:
    r = receipt("base", h)
    n = int(r["blockNumber"], 16)
    net, dep, wd, trades = {}, {}, {}, []
    for l in r["logs"]:
        t0 = l["topics"][0]
        if t0 == TRANSFER and l["address"] == USDC:
            v = int(l["data"], 16)
            a, b = addr(l["topics"][1]), addr(l["topics"][2])
            net[a] = net.get(a, 0) - v
            net[b] = net.get(b, 0) + v
        elif l["address"] == GATE and t0[:10] in (DEPOSIT, WITHDRAW):
            book = dep if t0[:10] == DEPOSIT else wd
            who = addr(l["topics"][2])
            book[who] = book.get(who, 0) + int(l["data"], 16) / 1e6
        elif t0[:10] == TRADE:
            w = [signed(x) for x in words(l["data"])]
            trades.append({"instrument": l["address"], "account": addr(l["topics"][2]), "size": w[0] / 1e18,
                           "notional": w[4] / 1e18, "avg_price": abs(w[4] / w[0]) if w[0] else None,
                           "amm_price_after": (w[6] / 2 ** 96) ** 2, "mark_price": w[7] / 1e18})
    loans = [int(l["data"], 16) / 1e6 for l in r["logs"] if l["topics"][0] == FLASH]
    helpers = {a: {"deposit": d, "withdraw": wd.get(a, 0), "gain": wd.get(a, 0) - d} for a, d in dep.items()}
    row = {"tx": h, "block": n, "time": block_time("base", n), "sender": r["from"], "contract": r["to"],
           "flash_loans_usdc": loans, "net_usdc": {a: v / 1e6 for a, v in net.items() if v}, "accounts": helpers, "trades": trades}
    out.append(row)
    print(h, row["time"], "instrument", {t["instrument"] for t in trades}, "trades", len(trades))
    print("  flash loans", loans, "net USDC", row["net_usdc"])
    for a, x in helpers.items():
        print("  %s deposit %.2f withdraw %.2f gain %.2f" % (a, x["deposit"], x["withdraw"], x["gain"]))
    for t in trades:
        print("  %s size %.4f avg %.2f amm %.2f mark %.2f" % (t["account"][:10], t["size"], t["avg_price"] or 0, t["amm_price_after"], t["mark_price"]))
exits = []
for h in ("0x3eff50c2a792dd7ab28f57d1fb2e8efc2ca24949891938d963c664dca6d6ea76",
          "0xe21cb59164b8f7393854fc734ac2115f798a32c4df78435299c241194495566c"):
    r = receipt("base", h)
    for l in r["logs"]:
        if l["topics"][0] == TRANSFER and l["address"] == USDC:
            exits.append({"tx": h, "time": block_time("base", int(r["blockNumber"], 16)), "from": addr(l["topics"][1]),
                          "to": addr(l["topics"][2]), "usdc": int(l["data"], 16) / 1e6})
            print("exit", exits[-1])
save("evidence.json", {"exits": exits, "checked": utc(time.time()), "transactions": out})
