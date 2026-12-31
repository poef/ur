(() => {
  const dialog = document.querySelector('#sussex');
  const frame = dialog.querySelector('iframe');
  const source = JSON.parse(document.querySelector('#hillside').textContent);
  const pulses = JSON.parse(document.querySelector('#sussex-light').textContent);
  // Keep the clean book before pagination, settings, progress or performance.
  const pristine = '<!doctype html>\n<html lang="en-GB">' + document.documentElement.innerHTML + '</html>';
  const openScene = () => {
    document.querySelector('#toc').close();
    dialog.showModal();
    frame.srcdoc = source;
  };
  window.sussexBook = {
    pulses,
    finish() {
      dialog.close();
      document.dispatchEvent(new Event('sussex-finished'));
    },
    save(take) {
      const marker = '<script id="sussex-light" type="application/json">';
      const i = pristine.indexOf(marker) + marker.length;
      const end = pristine.indexOf('<', i);
      const file = new Blob([pristine.slice(0,i),JSON.stringify(take),pristine.slice(end)],{type:'text/html'});
      const a = document.createElement('a');
      a.href=URL.createObjectURL(file);
      a.download = take.length ? 'Ur-with-a-light-in-Sussex.html' : 'Ur.html';
      a.click();
      setTimeout(()=>URL.revokeObjectURL(a.href),30000);
    }
  };
  const download = document.querySelector('#download-book');
  download.hidden = false;
  download.onclick = () => window.sussexBook.save(pulses);
  document.querySelector('#look').onclick=openScene;
  document.querySelector('#find-sussex').onclick=openScene;
  document.querySelector('#leave-sussex').onclick=()=>dialog.close();
  dialog.onclose=()=>{
    frame.contentWindow.postMessage({leave:true},'*');
    frame.removeAttribute('srcdoc');
  };
  frame.onload=()=>{if(dialog.open)frame.focus()};
  if(location.hash==='#sussex')window.addEventListener('load', openScene,{once:true});
})();
