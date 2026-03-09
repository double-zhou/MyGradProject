const { ethers } = require("hardhat");

async function main() {
    console.log("Starting deployment...");

    const [deployer] = await ethers.getSigners();
    console.log("Deploying contracts with the account:", deployer.address);

    // 1. 部署 EduToken
    const EduToken = await ethers.getContractFactory("EduToken");
    const eduToken = await EduToken.deploy();
    await eduToken.deployed();
    console.log("EduToken deployed to:", eduToken.address);

    // 2. 部署 EduCertificate
    const EduCertificate = await ethers.getContractFactory("EduCertificate");
    const eduCert = await EduCertificate.deploy();
    await eduCert.deployed();
    console.log("EduCertificate deployed to:", eduCert.address);

    console.log("\nDeployment completed successfully!");
    console.log("-------------------------------------------------");
    console.log("EduToken Address:", eduToken.address);
    console.log("EduCertificate Address:", eduCert.address);
    console.log("-------------------------------------------------");
    console.log("Please save these addresses to your Django settings.py");
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });
