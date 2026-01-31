function signup() {
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;
    const role = document.getElementById("role").value;

    if (!username || !password) {
        alert("Please fill in all fields.");
        return;
    }

    // Save user details (for now, using localStorage)
    localStorage.setItem("username", username);
    localStorage.setItem("password", password);
    localStorage.setItem("userRole", role);

    alert("Sign-up successful! Redirecting to login...");
    window.location.href = "signup-form.html";  // Redirect to login
}

function login() {
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;
    const storedUsername = localStorage.getItem("username");
    const storedPassword = localStorage.getItem("password");
    const role = localStorage.getItem("userRole");

    if (username === storedUsername && password === storedPassword) {
        alert("Login successful!");

        if (role === "admin") {
            window.location.href = "dashboard-admin.html";
        } else if (role === "user") {
            window.location.href = "dashboard-user.html";
        } else if (role === "police") {
            window.location.href = "dashboard-police.html";
        }
    } else {
        alert("Invalid username or password.");
    }
}

function forgotPassword() {
    alert("Redirecting to password reset page...");
    window.location.href = "signup-form.html"; // Future: Implement password reset feature
}

