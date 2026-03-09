require("@nomiclabs/hardhat-waffle");
require("dotenv").config();

// 处理私钥格式：确保有 0x 前缀
let privateKey = process.env.PRIVATE_KEY || "";
if (privateKey && !privateKey.startsWith("0x")) {
    privateKey = "0x" + privateKey;
}

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
    solidity: {
        version: "0.8.24",
        settings: {
            evmVersion: "cancun"
        }
    },
    networks: {
        sepolia: {
            url: process.env.SEPOLIA_RPC_URL || "https://rpc.sepolia.org",
            accounts: privateKey ? [privateKey] : [],
        },
    },
};
