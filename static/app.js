const userForm = document.querySelector("#user-form");
const userList = document.querySelector("#user-list");
const feedback = document.querySelector("#feedback");
const emptyState = document.querySelector("#empty-state");
const noResults = document.querySelector("#no-results");
const searchInput = document.querySelector("#search-input");

let users = [];
let editingId = null;

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const result = await response.json();
  if (!response.ok) {
    throw new Error(result.error || "Something went wrong. Please try again.");
  }
  return result;
}

function showFeedback(message, isError = false) {
  feedback.textContent = message;
  feedback.classList.toggle("feedback-error", isError);
  feedback.hidden = false;
}

function clearFeedback() {
  feedback.hidden = true;
  feedback.textContent = "";
  feedback.classList.remove("feedback-error");
}

function renderUsers() {
  const search = searchInput.value.trim().toLowerCase();
  const filteredUsers = users.filter((user) =>
    `${user.firstname} ${user.lastName} ${user.emailId}`.toLowerCase().includes(search)
  );

  userList.replaceChildren();
  document.querySelector("#user-count").textContent = users.length;
  emptyState.hidden = users.length !== 0;
  noResults.hidden = users.length === 0 || filteredUsers.length !== 0;

  filteredUsers.forEach((user) => {
    const row = document.createElement("tr");
    const personCell = document.createElement("td");
    const person = document.createElement("div");
    const avatar = document.createElement("span");
    const name = document.createElement("span");
    const emailCell = document.createElement("td");
    const actionsCell = document.createElement("td");
    const actions = document.createElement("div");
    const editButton = document.createElement("button");
    const deleteButton = document.createElement("button");

    person.className = "person-cell";
    avatar.className = "avatar";
    avatar.textContent = `${user.firstname.charAt(0)}${user.lastName.charAt(0)}`.toUpperCase();
    name.className = "person-name";
    name.textContent = `${user.firstname} ${user.lastName}`;
    person.append(avatar, name);
    personCell.append(person);
    emailCell.className = "email-cell";
    emailCell.textContent = user.emailId;
    actions.className = "row-actions";
    editButton.type = "button";
    editButton.className = "action-button";
    editButton.textContent = "Edit";
    editButton.addEventListener("click", () => startEdit(user));
    deleteButton.type = "button";
    deleteButton.className = "action-button action-delete";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", () => removeUser(user));
    actions.append(editButton, deleteButton);
    actionsCell.append(actions);
    row.append(personCell, emailCell, actionsCell);
    userList.append(row);
  });
}

async function loadUsers() {
  clearFeedback();
  try {
    const result = await requestJson("/api/users");
    users = result.users;
    renderUsers();
    return true;
  } catch (error) {
    showFeedback(error.message, true);
    return false;
  }
}

function startEdit(user) {
  editingId = user.id;
  userForm.elements.firstname.value = user.firstname;
  userForm.elements.lastName.value = user.lastName;
  userForm.elements.emailId.value = user.emailId;
  userForm.elements.password.value = "";
  userForm.elements.password.required = false;
  document.querySelector("#form-title").textContent = "Edit a person";
  document.querySelector("#form-badge").textContent = "02";
  document.querySelector("#submit-button").innerHTML = 'Save changes <span aria-hidden="true">→</span>';
  document.querySelector("#password-hint").textContent = "Optional";
  document.querySelector("#password").placeholder = "Leave blank to keep current password";
  document.querySelector("#password-note").textContent = "Enter a new password only if you want to change it.";
  document.querySelector("#cancel-button").hidden = false;
  clearFeedback();
  userForm.elements.firstname.focus();
}

function resetForm() {
  editingId = null;
  userForm.reset();
  userForm.elements.password.required = true;
  document.querySelector("#form-title").textContent = "Add a person";
  document.querySelector("#form-badge").textContent = "01";
  document.querySelector("#submit-button").innerHTML = 'Add person <span aria-hidden="true">→</span>';
  document.querySelector("#password-hint").textContent = "Required";
  document.querySelector("#password").placeholder = "Create a password";
  document.querySelector("#password-note").textContent = "Passwords are stored securely as hashes.";
  document.querySelector("#cancel-button").hidden = true;
}

async function removeUser(user) {
  if (!window.confirm(`Delete ${user.firstname} ${user.lastName}? This cannot be undone.`)) {
    return;
  }
  try {
    const result = await requestJson(`/api/users/${user.id}`, { method: "DELETE" });
    users = users.filter((item) => item.id !== user.id);
    if (editingId === user.id) resetForm();
    renderUsers();
    showFeedback(result.message);
  } catch (error) {
    showFeedback(error.message, true);
  }
}

userForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearFeedback();
  const data = Object.fromEntries(new FormData(userForm).entries());
  if (!data.password) delete data.password;
  const url = editingId === null ? "/api/users" : `/api/users/${editingId}`;
  const method = editingId === null ? "POST" : "PUT";

  try {
    const result = await requestJson(url, { method, body: JSON.stringify(data) });
    resetForm();
    if (await loadUsers()) showFeedback(result.message);
  } catch (error) {
    showFeedback(error.message, true);
  }
});

document.querySelector("#cancel-button").addEventListener("click", resetForm);
document.querySelector("#refresh-button").addEventListener("click", loadUsers);
searchInput.addEventListener("input", renderUsers);
userForm.elements.password.required = true;
loadUsers();
