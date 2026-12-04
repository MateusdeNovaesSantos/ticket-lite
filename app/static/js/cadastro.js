function togglePassword(btn) {
  const input = btn.previousElementSibling;
  const isPassword = input.type === 'password';
  
  input.type = isPassword ? 'text' : 'password';

  btn.setAttribute('aria-pressed', isPassword);
  btn.setAttribute('aria-label', isPassword ? 'Hide password' : 'Show password');
}

function profileMenu(btn){
  const img = btn.querySelector('img');
  const isOpen = img.classList.toggle('rotated');

  btn.setAttribute('aria-pressed', isOpen);
}