(() => {
  const root = document.documentElement
  let mode = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
  try { mode = localStorage.getItem('evidence-theme') || mode } catch {}
  root.dataset.theme = mode
  document.addEventListener('DOMContentLoaded', () => {
    const button = document.createElement('button')
    button.id = 'theme'
    button.type = 'button'
    function update(){
      button.textContent = mode === 'dark' ? '☀ Light' : '☾ Dark'
      button.setAttribute('aria-label','Switch to ' + (mode === 'dark' ? 'light' : 'dark') + ' mode')
    }
    button.onclick = () => {
      mode = mode === 'dark' ? 'light' : 'dark'
      root.dataset.theme = mode
      try { localStorage.setItem('evidence-theme',mode) } catch {}
      update()
    }
    update()
    document.querySelector('.mast').append(button)
  })
})()
