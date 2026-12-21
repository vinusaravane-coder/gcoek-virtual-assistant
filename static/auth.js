/**
 * GCOEK Virtual Assistant - Authentication Security & UX Script
 * Handles real-time password visibility toggling, strength checker, and matching validations.
 */

document.addEventListener("DOMContentLoaded", () => {
    initializePasswordToggles();
    initializePasswordStrengthMeter();
    initializePasswordMatchChecker();
});

/**
 * Requirement 1 & 3: Toggles password field input type between 'password' and 'text'
 * updates Font Awesome eye icon dynamically.
 */
function initializePasswordToggles() {
    const toggleButtons = document.querySelectorAll(".password-toggle-btn");

    toggleButtons.forEach(button => {
        button.addEventListener("click", (e) => {
            e.preventDefault(); // Prevent form submit or accidental actions
            
            const wrapper = button.closest(".password-wrapper");
            if (!wrapper) return;

            const passwordInput = wrapper.querySelector("input");
            const icon = button.querySelector("i");
            if (!passwordInput || !icon) return;

            // Toggle input type
            if (passwordInput.type === "password") {
                passwordInput.type = "text";
                icon.classList.remove("fa-eye-slash");
                icon.classList.add("fa-eye");
                button.setAttribute("aria-label", "Hide password");
            } else {
                passwordInput.type = "password";
                icon.classList.remove("fa-eye");
                icon.classList.add("fa-eye-slash");
                button.setAttribute("aria-label", "Show password");
            }

            // Refocus input to maintain keyboard flow
            passwordInput.focus();
        });

        // Enable keyboard execution via Spacebar or Enter when focused
        button.addEventListener("keydown", (e) => {
            if (e.key === " " || e.key === "Enter") {
                e.preventDefault();
                button.click();
            }
        });
    });
}

/**
 * Requirement 8 (Optional Enhancement): Password strength indicator.
 * Evaluates length, case variations, numbers, and special characters.
 */
function initializePasswordStrengthMeter() {
    const passwordInput = document.getElementById("password");
    const container = document.getElementById("strengthContainer");
    const fill = document.getElementById("strengthFill");
    const text = document.getElementById("strengthText");
    const isRegisterPage = !!document.getElementById("btnRegisterSubmit");

    if (!passwordInput || !container || !fill || !text || !isRegisterPage) return;

    passwordInput.addEventListener("input", () => {
        const val = passwordInput.value;
        if (!val) {
            container.classList.add("hidden");
            return;
        }

        container.classList.remove("hidden");
        const stats = checkPasswordStrength(val);
        
        // Update bar width and color based on score (0 to 5)
        let width = "0%";
        let color = "var(--danger)";
        let desc = "Very Weak";

        switch (stats.score) {
            case 0:
            case 1:
                width = "20%";
                color = "#ef4444"; // Red
                desc = "Weak";
                break;
            case 2:
                width = "40%";
                color = "#f97316"; // Orange
                desc = "Fair";
                break;
            case 3:
                width = "60%";
                color = "#eab308"; // Yellow
                desc = "Medium";
                break;
            case 4:
                width = "80%";
                color = "#3b82f6"; // Blue
                desc = "Good";
                break;
            case 5:
                width = "100%";
                color = "#10a37f"; // Cyber Emerald
                desc = "Strong & Secure";
                break;
        }

        fill.style.width = width;
        fill.style.backgroundColor = color;
        text.innerText = `Strength: ${desc}`;
        text.style.color = color;
    });
}

/**
 * Evaluates password strength criteria.
 */
function checkPasswordStrength(password) {
    let score = 0;
    
    if (password.length >= 8) score++; // Length rule
    if (/[a-z]/.test(password)) score++; // Lowercase rule
    if (/[A-Z]/.test(password)) score++; // Uppercase rule
    if (/[0-9]/.test(password)) score++; // Number rule
    if (/[^A-Za-z0-9]/.test(password)) score++; // Special char rule

    return { score };
}

/**
 * Requirement 2 & 8: Real-time confirm password validation.
 * Blocks form submission and performs animations if credentials mismatched.
 */
function initializePasswordMatchChecker() {
    const passwordInput = document.getElementById("password");
    const confirmInput = document.getElementById("confirm_password");
    const matchText = document.getElementById("matchText");
    const registerForm = document.querySelector("form");
    const submitBtn = document.getElementById("btnRegisterSubmit");

    if (!passwordInput || !confirmInput || !matchText || !registerForm || !submitBtn) return;

    function checkMatch() {
        const pVal = passwordInput.value;
        const cVal = confirmInput.value;

        if (!cVal) {
            matchText.classList.add("hidden");
            confirmInput.style.borderColor = "var(--surface-border)";
            return;
        }

        matchText.classList.remove("hidden");

        if (pVal === cVal) {
            matchText.innerText = "✓ Passwords Match";
            matchText.className = "match-text match-success";
            confirmInput.style.borderColor = "var(--success)";
            confirmInput.style.boxShadow = "0 0 10px rgba(16, 163, 127, 0.25)";
        } else {
            matchText.innerText = "✗ Passwords Do Not Match";
            matchText.className = "match-text match-error";
            confirmInput.style.borderColor = "var(--danger)";
            confirmInput.style.boxShadow = "0 0 10px rgba(239, 68, 68, 0.25)";
        }
    }

    passwordInput.addEventListener("input", checkMatch);
    confirmInput.addEventListener("input", checkMatch);

    // Dynamic submit blocking and modern shake animation on errors
    registerForm.addEventListener("submit", (e) => {
        const pVal = passwordInput.value;
        const cVal = confirmInput.value;

        if (pVal !== cVal) {
            e.preventDefault(); // Block form POST

            // Apply modern cyber shake animation to the form card
            const authCard = document.querySelector(".auth-card");
            authCard.classList.remove("shake");
            void authCard.offsetWidth; // Trigger reflow to restart animation
            authCard.classList.add("shake");

            // Focus on confirm input and display dynamic matching error
            confirmInput.focus();
            matchText.classList.remove("hidden");
            matchText.innerText = "✗ Registration Failed: Passwords must match!";
            matchText.className = "match-text match-error";
        }
    });
}
