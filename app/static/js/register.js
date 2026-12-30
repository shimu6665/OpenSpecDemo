(function () {
  "use strict";

  var AppApi = window.AppApi;
  var LIMITS = AppApi.LIMITS;

  var form = document.getElementById("register-form");
  var message = document.getElementById("form-message");
  var submitButton = document.getElementById("submit-button");
  var usernameInput = document.getElementById("username");
  var passwordInput = document.getElementById("password");

  function validate(username, password) {
    if (username.length < LIMITS.usernameMin || username.length > LIMITS.usernameMax) {
      return "用户名需为 " + LIMITS.usernameMin + "–" + LIMITS.usernameMax + " 个字符";
    }
    if (password.length < LIMITS.passwordMin) {
      return "密码不少于 " + LIMITS.passwordMin + " 个字符";
    }
    return "";
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    var username = usernameInput.value.trim();
    var password = passwordInput.value;
    var invalidReason = validate(username, password);
    if (invalidReason) {
      AppApi.showMessage(message, invalidReason, "error");
      return;
    }

    AppApi.showMessage(message, "");
    var restore = AppApi.setBusy(submitButton, true, "注册中…");

    AppApi.postJson("/auth/register", { username: username, password: password })
      .then(function (result) {
        if (result.ok) {
          form.reset();
          AppApi.showMessage(
            message,
            "注册成功，请前往登录页登录。",
            "success"
          );
          return;
        }
        AppApi.showMessage(message, result.message, "error");
      })
      .finally(restore);
  });
})();
