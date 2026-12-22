export async function toPhoto(file) {
  const img = await createImageBitmap(file)
  const size = Math.min(img.width, img.height)
  const canvas = Object.assign(document.createElement('canvas'), { width: 256, height: 256 })
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#fff'
  ctx.fillRect(0, 0, 256, 256)
  ctx.drawImage(img, (img.width - size) / 2, (img.height - size) / 2, size, size, 0, 0, 256, 256)
  return canvas.toDataURL('image/jpeg', 0.85)
}

