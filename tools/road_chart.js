(() => {
  const panel = document.getElementById('period-picker')
  const a = document.getElementById('start-year')
  const b = document.getElementById('end-year')
  const rows = document.querySelectorAll('#periods tbody tr')
  const message = document.getElementById('period-result')
  const data = @@ROAD_DATA@@
  function report() {
    const rates = data.map((series,i) => {
      const pairs = series.slice(Number(a.value) - 2019, Number(b.value) - 2018)
      const sum = k => pairs.reduce((acc,p) => acc + p[k],0)
      const n = sum(0), exposure = sum(1), rate = n * 1000000 / exposure
      rows[i].cells[1].textContent = n.toLocaleString('en-US')
      rows[i].cells[2].textContent = exposure.toLocaleString('en-US')
      rows[i].cells[3].textContent = rate.toFixed(1)
      return rate
    })
    const delta = rates[0] - rates[1]
    const range = a.value === b.value ? a.value : a.value+'–'+b.value.slice(2)
    message.textContent = range+' · The Czech rate was '+Math.abs(delta).toFixed(1)+(delta<0?' below':' above')+' the Dutch national rate per million person-years.'
  }
  a.addEventListener('change',() => {if (a.value>b.value) b.value=a.value
    report()})
  b.addEventListener('change',() => {if (b.value<a.value) a.value=b.value
    report()})
  document.getElementById('recent').onclick = () => {a.value='2023'
    b.value='2025'
    report()}
  panel.hidden = false
  report()
})()
