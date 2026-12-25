// TASKFLOW UTILITY FUNCTIONS

// Extract meaningful error messages from FastAPI responses
export function getErrorMessage(error) {

    if (typeof error?.detail === "string") {
        return error.detail;
    }

    // FastAPI validation errors
    if (Array.isArray(error?.detail)) {
        return error.detail
            .map(err => err.msg)
            .filter(Boolean)
            .join(". ");
    }

    // JavaScript errors
    if (typeof error?.message === "string") {
        return error.message;
    }

    return "An error occurred. Please try again.";
}


// Show a native HTML dialog by ID
export function showModal(dialogId) {

    const dialog = document.getElementById(dialogId);

    if (dialog instanceof HTMLDialogElement) {
        if (!dialog.open) {
            dialog.showModal();
        }

        return dialog;
    }

    console.error(`Dialog with ID "${dialogId}" was not found.`);
    return null;
}


// Hide a native HTML dialog by ID
export function hideModal(dialogId) {

    const dialog = document.getElementById(dialogId);

    if (dialog instanceof HTMLDialogElement && dialog.open) {
        dialog.close();
    }
}


// Display a success message
export function showSuccess(message) {

    const messageElement = document.getElementById("success-message");

    if (messageElement) {
        messageElement.textContent = message;
        return showModal("success-dialog");
    }
}


// Display an error message
export function showError(message) {

    const messageElement = document.getElementById("error-message");

    if (messageElement) {
        messageElement.textContent = message;
        return showModal("error-dialog");
    }
}
