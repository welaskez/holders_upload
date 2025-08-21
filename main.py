import asyncio
from typing import Any

import pandas as pd

from pytonapi import AsyncTonapi

JETTON_MASTER_ADDRESS = "ADDRESS"
TONAPI_API_KEY = "YOUR_API_KEY"  # https://tonconsole.com

tonapi = AsyncTonapi(api_key=TONAPI_API_KEY)


def upload_to_excel(data: list[dict[str, Any]], filename: str) -> None:
    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)


async def get_holders(jetton_master_address: str) -> list:
    jetton_info = await tonapi.jettons.get_info(jetton_master_address)

    holders = []
    for offset in range(0, jetton_info.holders_count, 1000):
        result = await tonapi.jettons.get_holders(account_id=jetton_master_address, offset=offset)

        for holder in result.addresses:
            contract_address = holder.owner.address.to_userfriendly()
            balance = round(float(holder.balance) / float(f"1e{jetton_info.metadata.decimals}"), 2)
            token_distribution = round((int(holder.balance) / int(jetton_info.total_supply)) * 100, 3)
            holders.append(
                {
                    "Адрес контракта": contract_address,
                    "Является кошельком": holder.owner.is_wallet,
                    "Баланс": balance,
                    "Процент сапплая": token_distribution
                }
            )

    return holders


if __name__ == '__main__':
    total_holders = asyncio.run(get_holders(JETTON_MASTER_ADDRESS))
    upload_to_excel(data=total_holders,  filename="holders.xlsx")
