function replacePracticeLink(url){
  const a = document.getElementById('practice-link');
  if(a){
    a.href = url;
  }
}

window.addEventListener('DOMContentLoaded', () => {
  if(!window.bootstrap){
    return;
  }
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  tooltipTriggerList.forEach(triggerEl => {
    new bootstrap.Tooltip(triggerEl);
  });
});
