// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";

contract EduToken is ERC20, Ownable {
    using ECDSA for bytes32;
    using MessageHashUtils for bytes32;

    // 记录已经使用过的 nonce，防止重放攻击
    mapping(address => mapping(uint256 => bool)) public usedNonces;

    // 后端签名者的地址 (Admin)
    address public signerAddress;

    event RewardClaimed(address indexed student, uint256 amount, uint256 nonce);

    constructor() ERC20("EduSmart Token", "EDU") Ownable(msg.sender) {
        signerAddress = msg.sender;
        // 初始给部署者铸造 100 万 token，用于后续平台的其他活动奖励池 (可选项)
        _mint(msg.sender, 1000000 * 10 ** decimals());
    }

    function setSignerAddress(address _signer) external onlyOwner {
        signerAddress = _signer;
    }

    /**
     * @dev 学生通过后端分配的签名来领取代币奖励 (Learn-to-Earn)
     * @param amount 奖励数量 (需包含 decimals)
     * @param nonce 随机数或唯一ID，防止同一张票据被领多次
     * @param signature 后端根据 (student, amount, nonce) 生成的签名
     */
    function claimReward(uint256 amount, uint256 nonce, bytes memory signature) external {
        require(!usedNonces[msg.sender][nonce], "Nonce already used");

        // 验证签名
        // 消息格式：hash(student_address, amount, nonce, address(this))
        bytes32 messageHash = keccak256(abi.encodePacked(msg.sender, amount, nonce, address(this)));
        bytes32 ethSignedMessageHash = messageHash.toEthSignedMessageHash();
        
        address recoveredSigner = ethSignedMessageHash.recover(signature);
        require(recoveredSigner == signerAddress, "Invalid signature");

        // 标记 nonce 已使用
        usedNonces[msg.sender][nonce] = true;

        // 铸造代币给学生
        _mint(msg.sender, amount);

        emit RewardClaimed(msg.sender, amount, nonce);
    }
}
