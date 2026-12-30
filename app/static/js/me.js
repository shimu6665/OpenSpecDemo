(function () {
  "use strict";

  var AppApi = window.AppApi;

  var message = document.getElementById("form-message");
  var profile = document.getElementById("profile");
  var idNode = document.getElementById("profile-id");
  var usernameNode = document.getElementById("profile-username");
  var logoutButton = document.getElementById("logout-button");

  function backToLogin() {
    AppApi.clearToken();
    window.location.replace("./login.html");
  }

  logoutButton.addEventListener("click", backToLogin);

  if (!AppApi.getToken()) {
    backToLogin();
    return;
  }

  AppApi.request("/auth/me", { auth: true }).then(function (result) {
    if (result.ok && result.data) {
      idNode.textContent = String(result.data.id);
      usernameNode.textContent = String(result.data.username);
      profile.hidden = false;
      return;
    }
    if (result.status === 401) {
      backToLogin();
      return;
    }
    AppApi.showMessage(message, result.message, "error");
  });
})();
