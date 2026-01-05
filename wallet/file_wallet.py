import logging

from web3 import Web3
import web3
import os
from decimal import Decimal as D
from decimal import getcontext

import requests

# https://web3-ethereum-defi.readthedocs.io/tutorials/transfer.html
logger = logging.getLogger()
getcontext().prec = 24


class File_Handler:
    def __init__(self, address):
        self.address = address
        self.glif_url = "https://api.node.glif.io/rpc/v0"
        self.url = "http://3.37.85.170:12000/rpc/v0"
        self.token = ""
        self.balance = 0
        self.one_file = "1000000000000000000"

    def is_valid(self, address):
        """
        response = {'jsonrpc': '2.0', 'result': 'f1tkql4fla5hwf6g7qqzj5bv7vhnp7tc2fkhiu5qi', 'id': 1}
        fail response = {'jsonrpc': '2.0', 'id': 1, 'error': {'code': 1, 'message': 'unknown address protocol'}}
        :param address: 지갑주소
        :return: bool
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            }
            method = "Filecoin.WalletValidateAddress"
            data = {"jsonrpc": "2.0", "method": method, "params": [address], "id": 1}

            response = requests.post(self.url, headers=headers, json=data).json()
            if isinstance(response, dict) and response:
                if "result" in response:
                    if address == response["result"]:
                        return True
        except Exception as ex:
            logger.error(f"Exception in is_valid {ex}")

        return False

    # create_wallet()
    def account_balance(self, address):
        """
        response = {'jsonrpc': '2.0', 'result': '1689999419415671668', 'id': 1}
        :param address: 지갑주소
        :return: float
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            }
            method = "Filecoin.WalletBalance"
            params = [address]
            data = {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}
            response = requests.post(self.url, headers=headers, json=data).json()
            if isinstance(response, dict) and response:
                if "result" in response:
                    result = response["result"]
                    balance = float(D(result) / D(self.one_file))
                    return balance

        except Exception as ex:
            logger.error(f"Exception in account balance {ex}")

        return 0

    def send_fil(self, wallet, amount):
        """
        response
        {'jsonrpc': '2.0', 'result': {'Message': {'Version': 0, 'To': 'f1tkql4fla5hwf6g7qqzj5bv7vhnp7tc2fkhiu5qi', 'From': 'f1k3il57nilqh6ilfkaliuuucrugby63ik7is3kkq', 'Nonce': 0, 'Value': '790000000000000000', 'GasLimit': 603460, 'GasFeeCap': '100754821', 'GasPremium': '101225', 'Method': 0, 'Params': None, 'CID': {'/': 'bafy2bzacebt7axzkcwzn3vhogn33qegf5ldkb45542uwq5u4xdh44maymq3nk'}}, 'Signature': {'Type': 1, 'Data': 'Nxmg4W5BYoDMfjTXBTQBr5Mwj7TH7cYTsnxDv2l9KssySur5U984mMBXtqGUDyZNWOj6DV/kE58eRdpksjJ5XgE='}, 'CID': {'/': 'bafy2bzaceapg2yfxgdtnulefakxhyy2ii6o5ey5fg7t775o6ijzmhvarxxio6'}}, 'id': 1}

        :param wallet:
        :param amount:
        :return:
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            }
            amount = int(D(str(amount)) * D(str(self.one_file)))
            payload = {
                "method": "Filecoin.MpoolPushMessage",
                "params": [
                    {
                        "Version": 0,
                        "To": wallet,
                        "From": self.address,
                        "Value": str(amount),
                        "Method": 0,
                    },
                    {"MaxFee": "0"},
                ],
                "jsonrpc": "2.0",
                "id": 1,
            }

            response = requests.post(self.url, headers=headers, json=payload).json()
            logger.debug(response)
            if isinstance(response, dict) and response:
                if "result" in response:
                    if "Message" in response["result"]:
                        if response["result"]["Message"]["CID"]["/"]:
                            id = response["result"]["Message"]["CID"]["/"]
                            return id
        # return the exception
        except Exception as ex:
            logger.error(f"Exception in send fil {ex}")

        return False

    def get_txid_info(self, txid):
        """
        {'jsonrpc': '2.0', 'result': {'Message': {'/': 'bafy2bzaceapg2yfxgdtnulefakxhyy2ii6o5ey5fg7t775o6ijzmhvarxxio6'}, 'Receipt': {'ExitCode': 0, 'Return': None, 'GasUsed': 489268}, 'ReturnDec': None, 'TipSet': [{'/': 'bafy2bzaceb5c6xu5yy7k5nrdvxizxx6ov3lmsek53xjy4mr4wzevwihefu6ea'}, {'/': 'bafy2bzacedffhbzts3ekignjr24esfgw26qjuwliyftjhbfd7yvdoh2tuvqci'}, {'/': 'bafy2bzacebijyunk36gyttp3juuzle36m3dmp622ikjicrimgt4ljnnfe3uua'}, {'/': 'bafy2bzacea2ckakbn7b62dp2rokinsiwdz4pdqom3wxka5sbyokh4h7uozzpa'}, {'/': 'bafy2bzacedh5mjvlsu3vq3qj3a3odqkaurpcl7ux6vfcodzusaecgzzodkr2a'}, {'/': 'bafy2bzaceazp3xqijnvbm4dbyibgpws6ujy4kxpfrjrnm2age7cmay7k7ophc'}], 'Height': 2606929}, 'id': 1}
        :param txid: cid
        :return: True
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            }
            method = "Filecoin.StateWaitMsg"
            data = {
                "jsonrpc": "2.0",
                "method": method,
                "params": [{"/": txid}, 0],
                "id": 1,
            }

            response = requests.post(self.url, headers=headers, json=data)
            response = response.json()
            print(response)
            if isinstance(response, dict) and response:
                if "Receipt" in response["result"]:
                    if response["result"]["Receipt"]["ExitCode"] == 0:
                        return True
        except Exception as ex:
            logger.error(f"Exception in get_txid_info {ex}")

        return False


class FileApi:
    def __init__(self):
        self.url = "http://3.37.85.170:12000/rpc/v0"
        self.token = ""

    def create_account(self):
        """
        response = {'jsonrpc': '2.0', 'result': 'f1jt6bl6mldyzxu3uapl6m6be5muuaq2wd5aame3q', 'id': 1}

        :return:  result
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            }
            method = "Filecoin.WalletNew"
            data = {
                "jsonrpc": "2.0",
                "method": method,
                "params": ["secp256k1"],
                "id": 1,
            }

            response = requests.post(self.url, headers=headers, json=data).json()
            print(response)
            if isinstance(response, dict) and response:
                if "result" in response:
                    result = response["result"]
                    return result

        except Exception as ex:
            logger.error(f"Exception in create_account {ex}")
        return False


if __name__ == "__main__":
    filecoin = File_Handler("f1k3il57nilqh6ilfkaliuuucrugby63ik7is3kkq")
    # a =filecoin.send_fil('f1tkql4fla5hwf6g7qqzj5bv7vhnp7tc2fkhiu5qi', 0.09)
    # print(a)
    # a = filecoin.get_txid_info('')
    # print(a)
    filcoin = FileApi()
    msg = filcoin.create_account()
    # print(msg)

