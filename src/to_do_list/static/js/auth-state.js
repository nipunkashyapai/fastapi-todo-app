let currentUser = null;
let userLoaded = false;
let fetchPromise = null;

// Fetch the currently authenticated user.
export async function getCurrentUser() {

    // Return cached user if we have already fetched it.
    if (userLoaded) {
        return currentUser;
    }

    // Reuse an ongoing request instead of sending another one.
    if (fetchPromise) {
        return fetchPromise;
    }

    const token = getToken();

    if (!token) {
        userLoaded = true;
        return null;
    }

    fetchPromise = (async () => {
        try {
            const response = await fetch("/api/users/me", {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            });

            // Token is invalid or expired.
            if (response.status === 401) {
                clearToken();
                currentUser = null;
                userLoaded = true;
                return null;
            }

            if (!response.ok) {
                throw new Error("Unable to fetch current user.");
            }

            currentUser = await response.json();
            userLoaded = true;

            return currentUser;

        } catch (error) {
            console.error("Error fetching current user:", error);
            return null;

        } finally {
            fetchPromise = null;
        }
    })();

    return fetchPromise;
}


// Log out the current user.
export function logout() {
    clearToken();
    clearUserCache();

    window.location.href = "/login";
}


// Get the stored JWT.
export function getToken() {
    return localStorage.getItem("access_token");
}


// Store the JWT after successful login.
export function setToken(token) {
    localStorage.setItem("access_token", token);

    // A new token means the previous cached user is no longer reliable.
    currentUser = null;
    userLoaded = false;
}


// Remove the JWT.
export function clearToken() {
    localStorage.removeItem("access_token");
}


// Clear the cached user.
export function clearUserCache() {
    currentUser = null;
    userLoaded = false;
}