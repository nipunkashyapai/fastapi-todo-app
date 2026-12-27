
import {
    getCurrentUser,
    getToken,
    logout,
    clearUserCache
} from "./auth-state.js";

import {
    getErrorMessage,
    showModal,
    hideModal,
    showSuccess,
    showError
} from "./utils.js";


// =========================================
// TASKFLOW - MAIN JAVASCRIPT
// =========================================


// =========================================
// 1. AUTHENTICATION INITIALIZATION
// =========================================

async function initializeDashboard() {

    const currentUser = await getCurrentUser();

    // Do not initialize the dashboard without authentication.
    if (!currentUser) {
        window.location.replace("/login");
        return;
    }


    // =========================================
    // 2. AUTHENTICATED API REQUEST HELPER
    // =========================================

    async function apiFetch(url, options = {}) {

        const token = getToken();

        // If the token disappeared, redirect to login.
        if (!token) {
            clearUserCache();
            window.location.replace("/login");
            throw new Error("You are not authenticated.");
        }

        const headers = new Headers(options.headers || {});

        headers.set("Authorization", `Bearer ${token}`);

        const response = await fetch(url, {
            ...options,
            headers
        });

        // Token expired, invalid or no longer accepted.
        if (response.status === 401) {

            localStorage.removeItem("access_token");
            clearUserCache();

            window.location.replace("/login");

            throw new Error("Your session has expired. Please log in again.");
        }

        return response;
    }


    // =========================================
    // 3. SET CURRENT YEAR
    // =========================================

    const yearEl = document.getElementById("year");

    if (yearEl) {
        yearEl.textContent = new Date().getFullYear();
    }


    // =========================================
    // 4. DOM ELEMENT REFERENCES
    // =========================================

    const taskList = document.getElementById("task-list");

    const taskCount = document.getElementById("task-count");

    const emptyState = document.getElementById("empty-state");


    // =========================================
    // 5. LOGOUT
    // =========================================

    document.querySelectorAll("[data-logout]").forEach(button => {

        button.addEventListener("click", () => {
            logout();
        });

    });


    // =========================================
    // 6. OPEN AND CLOSE DIALOGS
    // =========================================

    // Open dialogs.

    document.querySelectorAll("[data-dialog-open]").forEach(button => {

        button.addEventListener("click", () => {

            showModal(button.dataset.dialogOpen);

        });

    });


    // Close dialogs.

    document.querySelectorAll("[data-dialog-close]").forEach(button => {

        button.addEventListener("click", () => {

            const dialog = button.closest("dialog");

            if (dialog) {
                hideModal(dialog.id);
            }

        });

    });


    // =========================================
    // 7. API ERROR HANDLING
    // =========================================

    async function handleAPIError(response) {

        let errorData;

        try {

            errorData = await response.json();

        } catch {

            throw new Error(
                `Request failed with status ${response.status}`
            );

        }

        throw new Error(getErrorMessage(errorData));

    }


    // Read successful JSON responses.
    // A 204 response has no body.

    async function readResponse(response) {

        if (response.status === 204) {
            return null;
        }

        const contentType = response.headers.get("content-type") || "";

        if (!contentType.includes("application/json")) {
            return null;
        }

        return await response.json();

    }


    // =========================================
    // 8. UPDATE TASK COUNT AND EMPTY STATE
    // =========================================

    function updateTaskCount() {

        if (!taskList) {
            return;
        }

        const count = taskList.children.length;

        if (taskCount) {

            taskCount.textContent =
                `${count} ${count === 1 ? "Task" : "Tasks"}`;

        }

        if (emptyState) {

            emptyState.hidden = count !== 0;

        }

    }


    // =========================================
    // 9. CREATE USER
    // =========================================

    const createUserForm = document.getElementById("create-user-form");

    if (createUserForm) {

        createUserForm.addEventListener("submit", async event => {

            event.preventDefault();

            const formData = new FormData(createUserForm);

            const userData = Object.fromEntries(formData.entries());

            try {

                const response = await apiFetch("/api/users", {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(userData)

                });


                if (!response.ok) {
                    await handleAPIError(response);
                }


                const createdUser = await response.json();


                hideModal("create-user-dialog");

                createUserForm.reset();


                // Refresh the task owner dropdown.

                await loadUsers();


                showSuccess(
                    `User "${createdUser.username}" created successfully!`
                );


            } catch (error) {

                console.error("Create User Error:", error);

                showError(getErrorMessage(error));

            }

        });

    }


    // =========================================
    // 10. POPULATE TASK OWNER DROPDOWN
    // =========================================

    async function loadUsers() {

        const taskOwnerSelect = document.getElementById("task-owner");

        if (!taskOwnerSelect) {
            return;
        }

        try {

            const response = await apiFetch("/api/users");


            if (!response.ok) {
                await handleAPIError(response);
            }


            const users = await response.json();


            // Keep the placeholder and remove previous users.

            taskOwnerSelect.length = 1;


            users.forEach(user => {

                const option = document.createElement("option");

                option.value = user.id;

                option.textContent = user.username;

                taskOwnerSelect.appendChild(option);

            });


        } catch (error) {

            console.error("Load Users Error:", error);

            showError(getErrorMessage(error));

        }

    }


    // Load users when the page starts.

    loadUsers();


    // =========================================
    // 11. TASK CARD CREATION HELPER
    // =========================================

    function createTaskElement(task) {

        const taskElement = document.createElement("li");

        taskElement.className = "task-card";

        taskElement.dataset.taskId = task.id;


        if (task.done) {
            taskElement.classList.add("completed");
        }


        // -------------------------------------
        // Task information
        // -------------------------------------

        const taskInfo = document.createElement("div");

        taskInfo.className = "task-info";


        // Completion checkbox

        const checkbox = document.createElement("input");

        checkbox.type = "checkbox";

        checkbox.className = "task-done-checkbox";

        checkbox.checked = Boolean(task.done);

        checkbox.setAttribute(
            "aria-label",
            "Mark task as completed"
        );


        // Task indicator

        const indicator = document.createElement("span");

        indicator.className = task.done
            ? "task-indicator completed-indicator"
            : "task-indicator pending-indicator";


        // Task title

        const title = document.createElement("a");

        title.className = "task-title";

        title.href = `/tasks/${task.id}`;

        title.textContent = task.title;


        // Task description

        const description = document.createElement("p");

        description.className = "task-description";

        description.textContent = task.description ?? "";


        taskInfo.append(
            checkbox,
            indicator,
            title,
            description
        );


        // -------------------------------------
        // Task status
        // -------------------------------------

        const status = document.createElement("span");

        updateTaskStatus(status, Boolean(task.done));


        // -------------------------------------
        // Task action buttons
        // -------------------------------------

        const actions = document.createElement("div");

        actions.className = "task-actions";


        const viewButton = document.createElement("button");

        viewButton.type = "button";

        viewButton.textContent = "View";

        viewButton.dataset.taskAction = "view";


        const editButton = document.createElement("button");

        editButton.type = "button";

        editButton.textContent = "Edit";

        editButton.dataset.taskAction = "edit";


        const deleteButton = document.createElement("button");

        deleteButton.type = "button";

        deleteButton.textContent = "Delete";

        deleteButton.dataset.taskAction = "delete";


        actions.append(
            viewButton,
            editButton,
            deleteButton
        );


        // Combine all task elements.

        taskElement.append(
            taskInfo,
            status,
            actions
        );


        return taskElement;

    }


    // =========================================
    // 12. UPDATE TASK STATUS DISPLAY
    // =========================================

    function updateTaskStatus(statusElement, isDone) {

        statusElement.className = isDone
            ? "status-badge done"
            : "status-badge pending";


        const icon = document.createElement("span");

        icon.setAttribute("aria-hidden", "true");

        icon.textContent = isDone ? "✓" : "○";


        statusElement.replaceChildren(
            icon,
            document.createTextNode(isDone ? " Done" : " Pending")
        );

    }


    // =========================================
    // 13. CREATE TASK
    // =========================================

    const createTaskForm = document.getElementById("create-task-form");

    if (createTaskForm) {

        createTaskForm.addEventListener("submit", async event => {

            event.preventDefault();


            const formData = new FormData(createTaskForm);

            const taskData = Object.fromEntries(formData.entries());


            // FormData excludes unchecked checkboxes.

            taskData.done = document.getElementById("task-done").checked;


            // Convert user ID from string to number.

            taskData.user_id = Number(taskData.user_id);


            try {

                const response = await apiFetch("/api/tasks", {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(taskData)

                });


                if (!response.ok) {
                    await handleAPIError(response);
                }


                // Assumes POST returns the created task as JSON.

                const createdTask = await response.json();


                // Add the new task without refreshing.

                if (taskList) {

                    taskList.appendChild(
                        createTaskElement(createdTask)
                    );

                    updateTaskCount();

                }


                hideModal("create-task-dialog");

                createTaskForm.reset();


                showSuccess(
                    `Task "${createdTask.title}" created successfully!`
                );


            } catch (error) {

                console.error("Create Task Error:", error);

                showError(getErrorMessage(error));

            }

        });

    }


    // =========================================
    // 14. TASK LIST EVENT DELEGATION
    // Handles toggle, view, edit and delete.
    // =========================================

    if (taskList) {


        // -------------------------------------
        // 14A. TOGGLE TASK STATUS
        // -------------------------------------

        taskList.addEventListener("change", async event => {

            if (!event.target.matches(".task-done-checkbox")) {
                return;
            }


            const checkbox = event.target;

            const taskElement = checkbox.closest("[data-task-id]");


            if (!taskElement) {
                return;
            }


            const taskId = taskElement.dataset.taskId;

            const newStatus = checkbox.checked;

            const previousStatus = !newStatus;


            try {

                const response = await apiFetch(`/api/tasks/${taskId}`, {

                    method: "PATCH",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        done: newStatus
                    })

                });


                if (!response.ok) {
                    await handleAPIError(response);
                }


                // Supports both JSON responses and 204 No Content.

                const updatedTask = await readResponse(response);

                const finalStatus = updatedTask
                    ? Boolean(updatedTask.done)
                    : newStatus;


                checkbox.checked = finalStatus;


                // Update completed styling.

                taskElement.classList.toggle(
                    "completed",
                    finalStatus
                );


                // Update the task indicator.

                const indicator = taskElement.querySelector(
                    ".task-indicator"
                );

                if (indicator) {

                    indicator.className = finalStatus
                        ? "task-indicator completed-indicator"
                        : "task-indicator pending-indicator";

                }


                // Update the status badge.

                const status = taskElement.querySelector(".status-badge");

                if (status) {
                    updateTaskStatus(status, finalStatus);
                }


            } catch (error) {

                console.error("Toggle Task Error:", error);


                // Restore the previous checkbox state.

                checkbox.checked = previousStatus;


                showError(getErrorMessage(error));

            }

        });


        // -------------------------------------
        // 14B. VIEW, EDIT AND DELETE BUTTONS
        // -------------------------------------

        taskList.addEventListener("click", event => {

            const actionButton = event.target.closest("[data-task-action]");


            if (!actionButton) {
                return;
            }


            const taskElement = actionButton.closest("[data-task-id]");


            if (!taskElement) {
                return;
            }


            const taskId = taskElement.dataset.taskId;


            const title =
                taskElement.querySelector(".task-title")?.textContent.trim() ?? "";


            const description =
                taskElement.querySelector(".task-description")?.textContent.trim() ?? "";


            const action = actionButton.dataset.taskAction;


            // ---------------------------------
            // VIEW TASK
            // ---------------------------------

            if (action === "view") {

                document.getElementById("view-task-title").textContent = title;

                document.getElementById("view-task-description").textContent =
                    description;


                showModal("view-task-dialog");

            }


            // ---------------------------------
            // EDIT TASK
            // ---------------------------------

            else if (action === "edit") {

                document.getElementById("edit-task-id").value = taskId;

                document.getElementById("edit-task-title").value = title;

                document.getElementById("edit-task-description").value =
                    description;


                showModal("edit-task-dialog");

            }


            // ---------------------------------
            // DELETE TASK
            // ---------------------------------

            else if (action === "delete") {

                document.getElementById("delete-task-id").value = taskId;


                showModal("delete-task-dialog");

            }

        });

    }


    // =========================================
    // 15. EDIT TASK
    // =========================================

    const editTaskForm = document.getElementById("edit-task-form");

    if (editTaskForm) {

        editTaskForm.addEventListener("submit", async event => {

            event.preventDefault();


            const taskId = document.getElementById("edit-task-id").value;


            const taskData = {

                title: document.getElementById("edit-task-title").value,

                description: document.getElementById("edit-task-description").value

            };


            try {

                const response = await apiFetch(`/api/tasks/${taskId}`, {

                    method: "PATCH",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(taskData)

                });


                if (!response.ok) {
                    await handleAPIError(response);
                }


                // Supports JSON and 204 No Content.

                const updatedTask = await readResponse(response);


                // Merge backend response with submitted values.

                const finalTask = {
                    ...taskData,
                    ...(updatedTask ?? {})
                };


                const taskElement = document.querySelector(
                    `[data-task-id="${taskId}"]`
                );


                if (taskElement) {

                    const titleElement =
                        taskElement.querySelector(".task-title");

                    const descriptionElement =
                        taskElement.querySelector(".task-description");


                    if (titleElement) {
                        titleElement.textContent = finalTask.title;
                    }


                    if (descriptionElement) {

                        descriptionElement.textContent =
                            finalTask.description ?? "";

                    }

                }


                hideModal("edit-task-dialog");

                editTaskForm.reset();


                showSuccess(
                    `Task "${finalTask.title}" updated successfully!`
                );


            } catch (error) {

                console.error("Edit Task Error:", error);

                showError(getErrorMessage(error));

            }

        });

    }


    // =========================================
    // 16. DELETE TASK
    // =========================================

    const deleteTaskForm = document.getElementById("delete-task-form");

    if (deleteTaskForm) {

        deleteTaskForm.addEventListener("submit", async event => {

            event.preventDefault();


            const taskId = document.getElementById("delete-task-id").value;


            try {

                const response = await apiFetch(`/api/tasks/${taskId}`, {

                    method: "DELETE"

                });


                if (!response.ok) {
                    await handleAPIError(response);
                }


                // Remove the task from the DOM.

                const taskElement = document.querySelector(
                    `[data-task-id="${taskId}"]`
                );


                if (taskElement) {
                    taskElement.remove();
                }


                // Update task count and empty state.

                updateTaskCount();


                hideModal("delete-task-dialog");

                deleteTaskForm.reset();


                showSuccess("Task deleted successfully!");


            } catch (error) {

                console.error("Delete Task Error:", error);

                showError(getErrorMessage(error));

            }

        });

    }


    // =========================================
    // 17. INITIAL UI UPDATE
    // =========================================

    updateTaskCount();

}


// =========================================
// START DASHBOARD
// =========================================

initializeDashboard();
