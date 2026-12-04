export function playUiSound(file) {
  const audio = new Audio(`/${file}`)
  audio.volume = 0.25
  audio.play().catch(() => {})
}
