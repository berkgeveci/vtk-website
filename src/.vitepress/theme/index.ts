import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import SiteLayout from './SiteLayout.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout: SiteLayout
} satisfies Theme
