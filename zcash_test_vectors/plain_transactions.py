#!/usr/bin/env python3
import sys; assert sys.version_info[0] >= 3, "Python 3 required."

from .transaction import (
    LegacyTransaction,
    TransactionV5,
    OVERWINTER_TX_VERSION,
    SAPLING_TX_VERSION,
    NU5_TX_VERSION,
)
from .output import render_args, render_tv
from .rand import Rand


def main():
    args = render_args()

    from random import Random
    rng = Random(0xabad533d)
    def randbytes(l):
        ret = []
        while len(ret) < l:
            ret.append(rng.randrange(0, 256))
        return bytes(ret)
    rand = Rand(randbytes)

    test_vectors = []
    
    # Generate different transaction types
    tx_configs = [
        {"version": OVERWINTER_TX_VERSION, "description": "Overwinter transaction"},
        {"version": SAPLING_TX_VERSION, "description": "Sapling transaction"},
        {"version": NU5_TX_VERSION, "consensus_branch_id": 0xc2d6d0b4, "description": "NU5 transaction"},
    ]
    
    for config in tx_configs:
        # Generate multiple transactions of each type
        for i in range(5):
            if config["version"] == NU5_TX_VERSION:
                tx = TransactionV5(rand, config["consensus_branch_id"])
            else:
                tx = LegacyTransaction(rand, config["version"])
            
            test_vectors.append({
                'description': f"{config['description']} #{i+1}",
                'version': config["version"],
                'tx': bytes(tx),
                'txid': None,  # Could compute if needed
                'is_coinbase': 1 if getattr(tx, 'is_coinbase', lambda: False)() else 0,
                'has_sapling': 1 if len(getattr(tx, 'vSpendsSapling', [])) + len(getattr(tx, 'vOutputsSapling', [])) > 0 else 0,
                'has_orchard': 1 if (len(getattr(tx, 'vActionsOrchard', [])) > 0 if hasattr(tx, 'vActionsOrchard') else False) else 0,
                'transparent_inputs': len(tx.vin),
                'transparent_outputs': len(tx.vout),
            })

    render_tv(
        args,
        'plain_transactions',
        (
            ('description', {'rust_type': '&\'static str'}),
            ('version', 'u32'),
            ('tx', {'rust_type': 'Vec<u8>', 'bitcoin_flavoured': False}),
            ('txid', 'Option<[u8; 32]>'),
            ('is_coinbase', 'u8'),
            ('has_sapling', 'u8'),
            ('has_orchard', 'u8'),
            ('transparent_inputs', 'usize'),
            ('transparent_outputs', 'usize'),
        ),
        test_vectors,
    )


if __name__ == '__main__':
    main()