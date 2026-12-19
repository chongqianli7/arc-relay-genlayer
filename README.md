# Arc Relay

[Play](https://chongqianli7.github.io/arc-relay-genlayer/) · [Round 2](https://chongqianli7.github.io/arc-relay-genlayer/?id=2)

Hosts set two elemental gates. Challengers share a finite pool of 18 attacks. A miss spends that element for everyone, so each turn changes the options for the next player. The host cannot play or declare a winner.

## Rules and trust

Call `open_round("grass","ice")`, then use a separate wallet to call `play(id,"fire")`. GenLayer validators independently fetch the attack's [PokéAPI type data](https://pokeapi.co/api/v2/type/fire), check its identity and derive two ordered scores. Strict equivalence compares both values, including on misses. Zero, half, normal and double damage are encoded as 0, 1, 2 and 4 half-units. Only [4,4] sets SOLVED and records the first winning sender. Otherwise the round stays OPEN until all elements are spent, then becomes EXHAUSTED. Conflicting categories or failed requests abort the move.

Round 1 spent water before fire won. Host play and repeated water were rejected (HOST_CANNOT_PLAY and ELEMENT_USED). In round 2 ice scored [2,1] against rock and fire. Round 3 records a browser win. Round 2 can still change through public play, so a later snapshot mismatch needs inspection. Some pairs have no solution. The chart is live and community-maintained, and consensus cannot correct an upstream error. This is a public puzzle with no prizes, identity guarantees or hidden moves.

## Network and evidence

Stable Studionet 61999 · https://studio.genlayer.com/api

- [Contract 0x940B6749866d511e77a346A40D8481c1225FBF24](https://explorer-studio.genlayer.com/address/0x940B6749866d511e77a346A40D8481c1225FBF24)
- [Deployment](https://explorer-studio.genlayer.com/tx/0x419bf116763bbb021fd5feb6cfde51fdcfc60026a776a01c675a586127068787)
- [Script signatures and rejections](evidence/script.json) · [Browser demo signatures](evidence/browser.json) · [GenVM lint and SDK validation](evidence/lint.txt)

Browse without a wallet. Connect an injected EIP-6963 or EIP-1193 wallet such as MetaMask or OKX to sign. Verify the sender, action and network in the confirmation. Follow the receipt and refresh by record number if the final read fails. Use `total()` and `record(id)` to integrate. IDs start at 1. Record values are JSON strings.

## Reproduce

Use Node 22+, Python 3 and uv. From the repository root:

```sh
npm ci
npm test
uvx --from genvm-linter genvm-lint check contracts/main.py
npm run verify
npm run build
npm run dev
```

Local tests use fixtures. Verification is read-only and compares deployment bytes, SHA-256, FINALIZED receipts, MAJORITY_AGREE, execution outcomes including expected errors, and latest-final records. The public build is dist only. Browser evidence used temporary signing accounts in a separate build. Hardware and extension signatures were not tested.

**Write operations for maintainers only.** `node scripts/run.mjs fresh.json` deploys a separate instance and runs transactions using ephemeral Studionet accounts. To exercise the configured instance, build with `npm run build:demo`, serve dist-demo on localhost port 4174 and run `CHECK_CHROME=/path/to/chromium node scripts/browser.mjs fresh-browser.json`. This creates real records and uses the test faucet. Never publish dist-demo. The scripts require available RPC and faucet services.

## Public visitor checks

Chromium loaded the published site through a network relay forwarding page assets and RPC calls. The checks opened the wallet selector without an extension, matched each example's receipt link and measured no horizontal overflow. These are simulated viewports, separate from the local browser signing run.

[1440 × 1000](evidence/visitor-1440-1.png) · [390 × 844, case 2](evidence/visitor-390-2.png) · [390 × 844, case 3](evidence/visitor-390-3.png)
