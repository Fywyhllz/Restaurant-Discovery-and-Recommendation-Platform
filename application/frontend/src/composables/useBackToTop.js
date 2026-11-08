import { onMounted, onUnmounted, ref } from 'vue'

export function useBackToTop() {
  const showBackToTop = ref(false)
  const updateVisibility = () => {
    showBackToTop.value = window.scrollY > 320
  }
  const backToTop = () => {
    window.scrollTo({
      top: 0,
      behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
    })
  }
  onMounted(() => {
    updateVisibility()
    window.addEventListener('scroll', updateVisibility, { passive: true })
  })
  onUnmounted(() => window.removeEventListener('scroll', updateVisibility))
  return { showBackToTop, backToTop }
}
