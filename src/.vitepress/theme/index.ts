import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import SiteLayout from './SiteLayout.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout: SiteLayout,
  enhanceApp({ router, siteData }) {
    if (import.meta.env.SSR) return
    router.onBeforeRouteChange = (href) => {
      const url = new URL(href, location.href)
      if (url.pathname === siteData.value.base + 'gallery/webgpu.html') {
        location.assign(url.href)
        return false
      }
    }
  }
} satisfies Theme
