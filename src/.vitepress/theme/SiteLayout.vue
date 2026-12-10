<script setup lang="ts">
import { computed, provide } from 'vue'
import { dataSymbol, useData } from 'vitepress'
import DefaultTheme from 'vitepress/theme'

const data = useData()
provide(dataSymbol, {
  ...data,
  theme: computed(() => data.page.value.relativePath.startsWith('guide/')
    ? { ...data.theme.value, sidebarMenuLabel: 'Chapters' }
    : data.theme.value)
})
</script>

<template>
  <DefaultTheme.Layout>
    <template #layout-top>
      <div class="kitware-bar">
        <nav class="atlas-wrap kitware-bar-inner" aria-label="Kitware">
          <a href="https://www.kitware.com/">Kitware</a>
          <a href="https://www.kitware.com/open-source/">Open Source</a>
          <a class="kitware-support" href="https://www.kitware.com/support/">VTK Support</a>
        </nav>
      </div>
    </template>
    <template #layout-bottom>
      <footer class="kitware-footer">
        <div class="atlas-wrap kitware-footer-inner">
          <nav aria-label="Kitware resources">
            <a href="https://www.kitware.com/">Kitware</a>
            <a href="https://www.kitware.com/industry/">What We Do</a>
            <a href="https://www.kitware.com/open-source/">Open Source</a>
            <a href="https://www.kitware.com/training/">Training</a>
            <a href="https://www.kitware.com/privacy/">Privacy Notice</a>
            <a href="https://www.kitware.com/contact/">Contact</a>
          </nav>
          <p>VTK is developed by Kitware and the open-source community.</p>
        </div>
      </footer>
    </template>
  </DefaultTheme.Layout>
</template>
