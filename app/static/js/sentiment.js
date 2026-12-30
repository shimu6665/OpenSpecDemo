(function () {
  "use strict";

  var AppApi = window.AppApi;
  var TEXT_MAX = AppApi.LIMITS.textMax;

  var LABELS = {
    positive: { text: "正面", className: "is-positive" },
    negative: { text: "负面", className: "is-negative" },
    neutral: { text: "中性", className: "is-neutral" }
  };

  var form = document.getElementById("sentiment-form");
  var message = document.getElementById("form-message");
  var submitButton = document.getElementById("submit-button");
  var textInput = document.getElementById("text");
  var counter = document.getElementById("text-counter");
  var result = document.getElementById("result");
  var resultLabel = document.getElementById("result-label");
  var resultScore = document.getElementById("result-score");

  textInput.addEventListener("input", function () {
    counter.textContent = String(textInput.value.length);
  });

  function renderResult(data) {
    var label = LABELS[data.label] || { text: data.label, className: "is-neutral" };
    resultLabel.textContent = label.text;
    resultLabel.className = "result-label " + label.className;
    resultScore.textContent = "分值：" + Number(data.score).toFixed(2);
    result.className = "result is-visible";
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();

    var text = textInput.value.trim();
    if (!text) {
      result.className = "result";
      AppApi.showMessage(message, "请输入要分析的文本", "error");
      return;
    }
    if (text.length > TEXT_MAX) {
      result.className = "result";
      AppApi.showMessage(message, "文本长度不能超过 " + TEXT_MAX + " 个字符", "error");
      return;
    }

    AppApi.showMessage(message, "");
    var restore = AppApi.setBusy(submitButton, true, "分析中…");

    AppApi.postJson("/sentiment/analyze", { text: text })
      .then(function (response) {
        if (response.ok && response.data) {
          renderResult(response.data);
          return;
        }
        result.className = "result";
        AppApi.showMessage(message, response.message, "error");
      })
      .finally(restore);
  });
})();
