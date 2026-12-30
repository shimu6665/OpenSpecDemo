(function () {
  "use strict";

  var AppApi = window.AppApi;

  var form = document.getElementById("login-form");
  var message = document.getElementById("form-message");
  var submitButton = document.getElementById("submit-button");
  var usernameInput = document.getElementById("username");
  var passwordInput = document.getElementById("password");

  function goToProfile() {
    window.location.replace("./me.html");
  }

  // 已保存有效令牌时直接进入个人页；令牌失效则就地清除，留在登录页
  if (AppApi.getToken()) {
    AppApi.request("/auth/me", { auth: true }).then(function (result) {
      if (result.ok) {
        goToProfile();
        return;
      }
      AppApi.clearToken();
    });
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    var username = usernameInput.value.trim();
    var password = passwordInput.value;

    AppApi.showMessage(message, "");
    var restore = AppApi.setBusy(submitButton, true, "登录中…");

    AppApi.postJson("/auth/login", { username: username, password: password })
      .then(function (result) {
        if (result.ok && result.data && result.data.access_token) {
          AppApi.setToken(result.data.access_token);
          goToProfile();
          return;
        }
        AppApi.showMessage(message, result.message || "登录失败，请稍后重试", "error");
      })
      .finally(restore);
  });
})();
