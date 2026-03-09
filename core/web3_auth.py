"""
web3_auth.py - 区块链交互工具模块

提供以下功能：
1. 钱包绑定签名验证
2. 代币奖励签名生成 (用于前端调用合约 claimReward)
3. NFT 证书铸造 (后端直接调用合约)
"""

import json
import secrets
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3
from django.conf import settings


def get_w3():
    """获取 Web3 实例"""
    return Web3(Web3.HTTPProvider(settings.BLOCKCHAIN_RPC_URL))


def generate_nonce():
    """生成随机 nonce 用于钱包签名验证"""
    return secrets.token_hex(16)


def verify_wallet_signature(wallet_address, signature, nonce):
    """
    验证用户通过 MetaMask 签名的消息，确认钱包所有权。
    前端签名的消息格式: "EduSmart Login Nonce: {nonce}"
    """
    message = f"EduSmart Login Nonce: {nonce}"
    encoded_message = encode_defunct(text=message)
    try:
        recovered_address = Account.recover_message(
            encoded_message, signature=signature
        )
        return recovered_address.lower() == wallet_address.lower()
    except Exception:
        return False


def generate_reward_signature(student_address, amount, nonce):
    """
    后端为学生生成代币奖励的签名凭证。
    学生拿着这个签名去前端调用合约的 claimReward() 领取代币。
    签名消息格式: keccak256(student_address, amount, nonce, contract_address)
    """
    w3 = get_w3()
    private_key = settings.BLOCKCHAIN_SIGNER_PRIVATE_KEY
    token_address = settings.EDU_TOKEN_ADDRESS

    # 与合约中的签名格式保持一致
    message_hash = Web3.solidity_keccak(
        ["address", "uint256", "uint256", "address"],
        [
            Web3.to_checksum_address(student_address),
            amount,
            nonce,
            Web3.to_checksum_address(token_address),
        ],
    )

    # 使用 EIP-191 签名
    signed = Account.signHash(message_hash, private_key=private_key)
    return signed.signature.hex()


def get_token_balance(wallet_address):
    """查询用户在合约中的 $EDU 代币余额"""
    w3 = get_w3()
    with open(settings.EDU_TOKEN_ABI_PATH, "r") as f:
        abi = json.load(f)
    contract = w3.eth.contract(
        address=Web3.to_checksum_address(settings.EDU_TOKEN_ADDRESS), abi=abi
    )
    balance = contract.functions.balanceOf(
        Web3.to_checksum_address(wallet_address)
    ).call()
    # 返回以 ether 为单位的余额 (除以 10^18)
    return w3.from_wei(balance, "ether")


def mint_certificate(student_address, course_id, token_uri=""):
    """
    平台管理员 (Owner) 为学生发放在链上的 SBT 结业证书。
    此交易由后端私钥发起，平台支付 Gas 费。
    """
    w3 = get_w3()
    private_key = settings.BLOCKCHAIN_SIGNER_PRIVATE_KEY
    account = Account.from_key(private_key)

    with open(settings.EDU_CERTIFICATE_ABI_PATH, "r") as f:
        abi = json.load(f)

    contract = w3.eth.contract(
        address=Web3.to_checksum_address(settings.EDU_CERTIFICATE_ADDRESS), abi=abi
    )

    # 构建交易
    nonce = w3.eth.get_transaction_count(account.address)
    txn = contract.functions.safeMint(
        Web3.to_checksum_address(student_address), token_uri, course_id
    ).build_transaction(
        {
            "chainId": 11155111,  # Sepolia Chain ID
            "gas": 300000,
            "maxFeePerGas": w3.to_wei("10", "gwei"),
            "maxPriorityFeePerGas": w3.to_wei("2", "gwei"),
            "nonce": nonce,
        }
    )

    # 签名并发送交易
    signed_txn = w3.eth.account.sign_transaction(txn, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)

    return tx_hash.hex()
