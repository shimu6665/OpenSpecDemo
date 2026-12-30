/**
 * 前端公共模块：令牌读写、接口调用封装、错误归一化与校验常量。
 * 通过全局对象 AppApi 暴露，页面脚本在它之后按顺序加载。
 */
(function (global) {
  "use strict";

  var TOKEN_KEY = "access_token";

  // 与后端 app/schemas.py 的取值保持一致
  var LIMITS = {
    usernameMin: 3,
    usernameMax: 32,
    passwordMin: 8,
    textMax: 2000
  };

  function getToken() {
    try {
      return global.localStorage.getItem(TOKEN_KEY);
    } catch (error) {
      return null;
    }
  }

  function setToken(token) {
    try {
      global.localStorage.setItem(TOKEN_KEY, token);
    } catch (error) {
      /* 隐私模式下写入会失败，忽略即可 */
    }
  }

  function clearToken() {
    try {
      global.localStorage.removeItem(TOKEN_KEY);
    } catch (error) {
      /* 同上 */
    }
  }

  function extractMessage(status, payload) {
    if (payload) {
      if (typeof payload.detail === "string" && payload.detail) {
        return payload.detail;
      }
      if (Array.isArray(payload.detail) && payload.detail.length > 0) {
        var first = payload.detail[0];
        if (first && typeof first.msg === "string" && first.msg) {
          return first.msg;
        }
      }
      if (typeof payload.message === "string" && payload.message) {
        return payload.message;
      }
    }
    return "请求失败（状态码 " + status + "）";
  }

  /**
   * 调用接口，永不抛出异常。
   * 返回 {ok: true, status, data} 或 {ok: false, status, message}。
   */
  function request(path, options) {
    options = options || {};
    var headers = { "Content-Type": "application/json" };
    var init = { method: options.method || "GET", headers: headers };

    if (options.body !== undefined) {
      init.body = JSON.stringify(options.body);
    }
    if (options.auth) {
      var token = getToken();
      if (!token) {
        return Promise.resolve({ ok: false, status: 401, message: "尚未登录或登录已失效" });
      }
      headers.Authorization = "Bearer " + token;
    }

    return global
      .fetch(path, init)
      .then(function (response) {
        return response.text().then(function (text) {
          var payload = null;
          if (text) {
            try {
              payload = JSON.parse(text);
            } catch (error) {
              payload = null;
            }
          }
          if (response.ok) {
            return { ok: true, status: response.status, data: payload };
          }
          return {
            ok: false,
            status: response.status,
            message: extractMessage(response.status, payload)
          };
        });
      })
      .catch(function () {
        return { ok: false, status: 0, message: "网络异常，请确认服务已启动后重试" };
      });
  }

  function postJson(path, body, options) {
    var merged = options || {};
    merged.method = "POST";
    merged.body = body;
    return request(path, merged);
  }

  /** 请求期间禁用按钮并切换文案，返回恢复函数。 */
  function setBusy(button, busy, busyLabel) {
    if (!button) {
      return function () {};
    }
    if (busy) {
      button.dataset.idleLabel = button.textContent;
      button.disabled = true;
      if (busyLabel) {
        button.textContent = busyLabel;
      }
      return function () {
        button.disabled = false;
        button.textContent = button.dataset.idleLabel || button.textContent;
      };
    }
    button.disabled = false;
    if (button.dataset.idleLabel) {
      button.textContent = button.dataset.idleLabel;
    }
    return function () {};
  }

  /** 展示提示信息；kind 取 error / success / info。 */
  function showMessage(node, text, kind) {
    if (!node) {
      return;
    }
    if (!text) {
      node.textContent = "";
      node.className = "msg";
      return;
    }
    node.textContent = text;
    node.className = "msg is-visible is-" + (kind || "info");
  }

  global.AppApi = {
    TOKEN_KEY: TOKEN_KEY,
    LIMITS: LIMITS,
    getToken: getToken,
    setToken: setToken,
    clearToken: clearToken,
    request: request,
    postJson: postJson,
    setBusy: setBusy,
    showMessage: showMessage
  };
})(window);
