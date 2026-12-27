
import { setToken } from "./auth-state.js";

// Extract a readable error message from FastAPI responses.
async function getErrorMessage(response, fallbackMessage) {
    try {
        const data = await response.json();

        if (Array.isArray(data.detail)) {
            return data.detail
                .map(error => error.msg)
                .join(", ");
        }

        if (typeof data.detail === "string") {
            return data.detail;
        }

        return fallbackMessage;

    } catch {
        return fallbackMessage;
    }
}


// ========================================
// REGISTRATION
// ========================================

const registerForm = document.querySelector("#register-form");

if (registerForm) {
    registerForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const username = document
            .querySelector("#register-username")
            .value.trim();

        const email = document
            .querySelector("#register-email")
            .value.trim();

        const password = document
            .querySelector("#register-password")
            .value;

        const confirmPassword = document
            .querySelector("#confirm-password")
            .value;

        const errorElement = document.querySelector("#register-error");
        const submitButton = registerForm.querySelector(
            'button[type="submit"]'
        );

        // Clear previous errors.
        errorElement.textContent = "";
        errorElement.hidden = true;

        // Frontend password confirmation.
        if (password !== confirmPassword) {
            errorElement.textContent = "Passwords do not match.";
            errorElement.hidden = false;
            return;
        }

        // Prevent multiple submissions.
        submitButton.disabled = true;
        submitButton.textContent = "Creating Account...";

        try {
            const response = await fetch("/api/users", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    username,
                    email,
                    password
                })
            });

            if (!response.ok) {
                const message = await getErrorMessage(
                    response,
                    "Registration failed."
                );

                throw new Error(message);
            }

            // Registration successful.
            alert("Account created successfully! Please log in.");

            window.location.href = "/login";

        } catch (error) {
            errorElement.textContent =
                error.message || "Something went wrong.";

            errorElement.hidden = false;

        } finally {
            submitButton.disabled = false;
            submitButton.textContent = "Create Account";
        }
    });
}


// ========================================
// LOGIN
// ========================================

const loginForm = document.querySelector("#login-form");

if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const username = document
            .querySelector("#login-email")
            .value.trim();

        const password = document
            .querySelector("#login-password")
            .value;

        const errorElement = document.querySelector("#login-error");
        const submitButton = loginForm.querySelector(
            'button[type="submit"]'
        );

        // Clear previous errors.
        errorElement.textContent = "";
        errorElement.hidden = true;

        // Prevent multiple submissions.
        submitButton.disabled = true;
        submitButton.textContent = "Logging in...";

        try {
            const formData = new URLSearchParams();

            formData.append("username", username);
            formData.append("password", password);

            const response = await fetch("/api/users/token", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                body: formData
            });

            if (!response.ok) {
                const message = await getErrorMessage(
                    response,
                    "Invalid email or password."
                );

                throw new Error(message);
            }

            const data = await response.json();

            // Store the access token using auth-state.js.
            setToken(data.access_token);

            // Redirect to the dashboard.
            window.location.href = "/tasks";

        } catch (error) {
            errorElement.textContent =
                error.message || "Something went wrong.";

            errorElement.hidden = false;

        } finally {
            submitButton.disabled = false;
            submitButton.textContent = "Login";
        }
    });
}