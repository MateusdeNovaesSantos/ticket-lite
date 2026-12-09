function togglePassword(btn) {
  const input = btn.previousElementSibling;
  const isPassword = input.type === 'password';
  
  input.type = isPassword ? 'text' : 'password';

  btn.setAttribute('aria-pressed', isPassword);
  btn.setAttribute('aria-label', isPassword ? 'Hide password' : 'Show password');
}