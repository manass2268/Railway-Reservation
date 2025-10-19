document.getElementById('loginForm').addEventListener('submit', function(e) {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    if (!username || !password) {
        alert('Please enter both User ID and Password to login.');
        return;
    }
    fetch('http://localhost:5000/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    })
    .then(res => res.json())
    .then(result => {
        if(result.success){
            alert('Login successful!');
            window.location.href = 'dashboard.html'; // Create this page for post-login
        } else {
            alert('Login failed: ' + result.message);
        }
    })
    .catch(() => alert('Server error. Please try again later.'));
});