// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract EduCertificate is ERC721, ERC721URIStorage, Ownable {
    uint256 private _nextTokenId;

    event CertificateMinted(address indexed student, uint256 indexed tokenId, uint256 courseId);

    constructor() ERC721("EduSmart Certificate", "EDUCERT") Ownable(msg.sender) {}

    /**
     * @dev 只有平台管理员 (Owner) 可以为学生颁发结业证书
     * @param student 学生的钱包地址
     * @param tokenURI 证书元数据地址 (IPFS 链接或后端 API 链接)
     * @param courseId 课程 ID 记录
     */
    function safeMint(address student, string memory tokenURI, uint256 courseId) external onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(student, tokenId);
        _setTokenURI(tokenId, tokenURI);
        
        emit CertificateMinted(student, tokenId, courseId);
    }

    /**
     * @dev 灵魂绑定 (Soulbound Token) 核心逻辑：禁止转移
     * 覆盖 _update 方法，如果不是从地址 0 发出（即 mint 操作），且不是发送到地址 0（即 burn 操作），则抛出异常。
     */
    function _update(address to, uint256 tokenId, address auth)
        internal
        override
        returns (address)
    {
        address from = _ownerOf(tokenId);
        // 如果是铸造 (from == 0) 或者销毁 (to == 0) 则允许，否则禁止转移
        require(from == address(0) || to == address(0), "EduCertificate: Soulbound token cannot be transferred");
        return super._update(to, tokenId, auth);
    }

    // The following functions are overrides required by Solidity.
    function tokenURI(uint256 tokenId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (string memory)
    {
        return super.tokenURI(tokenId);
    }

    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721URIStorage)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}
