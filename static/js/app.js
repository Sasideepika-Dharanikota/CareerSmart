const roleOptions = document.querySelectorAll('.role-option');
roleOptions.forEach(option => {
  option.addEventListener('click', () => {
    roleOptions.forEach(opt => opt.classList.remove('selected'));
    option.classList.add('selected');
    const input = option.querySelector('input');
    if (input) input.checked = true;
  });
});

const meters = document.querySelectorAll('.meter-fill');
window.addEventListener('load', () => {
  meters.forEach(meter => {
    meter.style.transform = `translateY(${100 - parseFloat(meter.style.getPropertyValue('--fill') || 0)}%)`;
  });
});

const progressBars = document.querySelectorAll('.progress');
progressBars.forEach(bar => {
  const value = bar.style.getPropertyValue('--value') || 0;
  bar.style.setProperty('--value', Math.min(100, Math.max(0, parseFloat(value))));
});

// Theme Toggle Logic
const themeToggleBtn = document.getElementById('theme-toggle');
if (themeToggleBtn) {
  themeToggleBtn.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    if (newTheme === 'light') {
      document.documentElement.setAttribute('data-theme', 'light');
      localStorage.setItem('theme', 'light');
    } else {
      document.documentElement.removeAttribute('data-theme');
      localStorage.setItem('theme', 'dark');
    }
  });
}
