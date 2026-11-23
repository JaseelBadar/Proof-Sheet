const sharp = require('sharp');

async function main() {
  const [, , source, output] = process.argv;
  await sharp(source, { density: 144 })
    .resize(1179, 2556, { kernel: 'lanczos3' })
    .removeAlpha()
    .png({ compressionLevel: 7 })
    .toFile(output);
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
