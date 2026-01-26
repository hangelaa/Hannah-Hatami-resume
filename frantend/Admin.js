// admin.js - نسخه اصلاح شده
const API_BASE = "http://localhost:8000";
const ADMIN_PASSWORD = "admin123";

let currentRequests = [];

// نمایش پیام
function showMessage(elementId, message, type = "success") {
  const element = document.getElementById(elementId);
  element.textContent = message;
  element.className = `message ${type}`;
  element.style.display = "block";

  setTimeout(() => {
    element.style.display = "none";
  }, 5000);
}

// لاگین
async function login() {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  if (password !== ADMIN_PASSWORD) {
    showMessage("loginMessage", "❌ رمز عبور نامعتبر است", "error");
    return;
  }

  // لاگین موفق
  document.getElementById("loginSection").style.display = "none";
  document.getElementById("adminSection").style.display = "block";

  // بارگیری درخواست‌ها
  await loadRequests();
}

// خروج
function logout() {
  document.getElementById("loginSection").style.display = "block";
  document.getElementById("adminSection").style.display = "none";
  document.getElementById("password").value = "";
  showMessage("loginMessage", "✅ با موفقیت خارج شدید", "success");
}

// بارگیری درخواست‌ها
async function loadRequests() {
  try {
    showMessage("adminMessage", "🔄 در حال بارگیری درخواست‌ها...", "success");

    const response = await fetch(
      `${API_BASE}/admin/requests?password=${ADMIN_PASSWORD}`
    );

    if (!response.ok) {
      throw new Error(`خطا: ${response.status}`);
    }

    const result = await response.json();

    if (result.status === "success") {
      currentRequests = result.data || [];
      renderRequests();
      updateStats();
      showMessage(
        "adminMessage",
        `✅ ${currentRequests.length} درخواست بارگیری شد`,
        "success"
      );
    } else {
      throw new Error(result.message || "خطا در دریافت داده‌ها");
    }
  } catch (error) {
    console.error("Error loading requests:", error);
    showMessage("adminMessage", `❌ ${error.message}`, "error");
  }
}

// رندر درخواست‌ها در جدول
function renderRequests() {
  const tableBody = document.getElementById("requestsTableBody");
  const recordCount = document.getElementById("recordCount");

  if (currentRequests.length === 0) {
    tableBody.innerHTML = `
            <tr>
                <td colspan="8" style="text-align: center; padding: 40px; color: #666;">
                    📭 هیچ درخواستی ثبت نشده است
                </td>
            </tr>
        `;
    recordCount.textContent = "0";
    return;
  }

  tableBody.innerHTML = currentRequests
    .map(
      (request) => `
        <tr>
            <td><strong>${request.id}</strong></td>
            <td>${request.name}</td>
            <td><a href="mailto:${request.email}">${request.email}</a></td>
            <td>${request.project_title}</td>
            <td>${request.experience_level}</td>
            <td>${formatDate(request.created_at)}</td>
            <td>
                <span class="status status-${request.status || "pending"}">
                    ${getStatusText(request.status)}
                </span>
            </td>
            <td>
                <button class="action-btn view-btn" onclick="viewDetails('${
                  request.id
                }')">
                    👁️ مشاهده
                </button>
                <button class="action-btn update-btn" onclick="updateStatus('${
                  request.id
                }')">
                    ✏️ وضعیت
                </button>
                <button class="action-btn delete-btn" onclick="deleteRequest('${
                  request.id
                }')">
                    🗑️ حذف
                </button>
            </td>
        </tr>
    `
    )
    .join("");

  recordCount.textContent = currentRequests.length;
}

// آپدیت آمار
function updateStats() {
  const total = currentRequests.length;
  const pending = currentRequests.filter(
    (r) => (r.status || "pending") === "pending"
  ).length;
  const reviewed = currentRequests.filter(
    (r) => r.status === "reviewed"
  ).length;

  document.getElementById("totalRequests").textContent = total;
  document.getElementById("pendingRequests").textContent = pending;
  document.getElementById("reviewedRequests").textContent = reviewed;
}

// مشاهده جزئیات
async function viewDetails(requestId) {
  requestId = String(requestId);
  const request = currentRequests.find((r) => String(r.id) === requestId);

  if (!request) {
    showMessage("adminMessage", "❌ درخواست پیدا نشد", "error");
    return;
  }

  const detailsDiv = document.getElementById("requestDetails");
  detailsDiv.innerHTML = `
        <div style="background: #f9f9f9; padding: 20px; border-radius: 10px;">
            <p><strong>🔖 شناسه:</strong> ${request.id}</p>
            <p><strong>👤 نام:</strong> ${request.name}</p>
            <p><strong>📧 ایمیل:</strong> <a href="mailto:${request.email}">${
    request.email
  }</a></p>
            <p><strong>📝 عنوان پروژه:</strong> ${request.project_title}</p>
            <p><strong>📄 توضیحات:</strong><br><div style="background: white; padding: 15px; border-radius: 8px; margin-top: 5px; border: 1px solid #ddd;">${
              request.description
            }</div></p>
            <p><strong>📊 سطح تجربه:</strong> ${request.experience_level}</p>
            <p><strong>🏷️ وضعیت:</strong> <span class="status status-${
              request.status || "pending"
            }">${getStatusText(request.status)}</span></p>
            <p><strong>📅 تاریخ ثبت:</strong> ${formatDate(
              request.created_at,
              true
            )}</p>
        </div>
    `;

  document.getElementById("detailsModal").style.display = "flex";
}

// بستن مودال
function closeModal() {
  document.getElementById("detailsModal").style.display = "none";
}

// حذف درخواست
async function deleteRequest(requestId) {
  requestId = String(requestId);

  if (
    !confirm(
      `آیا از حذف درخواست #${requestId} مطمئن هستید؟\n\nاین عمل غیرقابل بازگشت است.`
    )
  ) {
    return;
  }

  try {
    showMessage("adminMessage", "🔄 در حال حذف درخواست...", "success");

    const response = await fetch(
      `${API_BASE}/admin/requests/${encodeURIComponent(
        requestId
      )}?password=${ADMIN_PASSWORD}`,
      {
        method: "DELETE",
        headers: {
          "Content-Type": "application/json",
        },
      }
    );

    const result = await response.json();

    if (response.ok && result.status === "success") {
      showMessage("adminMessage", `✅ ${result.message}`, "success");
      await loadRequests(); // بارگیری مجدد
    } else {
      throw new Error(result.message || "خطا در حذف درخواست");
    }
  } catch (error) {
    console.error("Error deleting request:", error);
    showMessage("adminMessage", `❌ ${error.message}`, "error");
  }
}

// آپدیت وضعیت
async function updateStatus(requestId) {
  requestId = String(requestId);
  const request = currentRequests.find((r) => String(r.id) === requestId);

  if (!request) {
    showMessage("adminMessage", "❌ درخواست پیدا نشد", "error");
    return;
  }

  const statusOptions = {
    pending: "⏳ در انتظار",
    reviewed: "👁️ بررسی شده",
    completed: "✅ تکمیل شده",
  };

  let statusList = "";
  for (const [key, value] of Object.entries(statusOptions)) {
    statusList += `${key} - ${value}\n`;
  }

  const newStatus = prompt(
    `وضعیت جدید را برای درخواست #${requestId} وارد کنید:\n\n` +
      statusList +
      `\nوضعیت فعلی: ${request.status || "pending"}`,
    request.status || "pending"
  );

  if (!newStatus) return;

  // بررسی معتبر بودن وضعیت
  if (!["pending", "reviewed", "completed"].includes(newStatus.toLowerCase())) {
    showMessage("adminMessage", "❌ وضعیت نامعتبر است", "error");
    return;
  }

  try {
    showMessage("adminMessage", "🔄 در حال آپدیت وضعیت...", "success");

    const response = await fetch(
      `${API_BASE}/admin/requests/${encodeURIComponent(
        requestId
      )}/status?password=${ADMIN_PASSWORD}&status=${encodeURIComponent(
        newStatus
      )}`,
      {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
      }
    );

    const result = await response.json();

    if (response.ok && result.status === "success") {
      showMessage("adminMessage", `✅ ${result.message}`, "success");
      await loadRequests(); // بارگیری مجدد
    } else {
      throw new Error(result.message || "خطا در آپدیت وضعیت");
    }
  } catch (error) {
    console.error("Error updating status:", error);
    showMessage("adminMessage", `❌ ${error.message}`, "error");
  }
}

// helper functions
function formatDate(dateString, full = false) {
  if (!dateString) return "نامشخص";

  try {
    const date = new Date(dateString);
    if (isNaN(date.getTime())) {
      return dateString;
    }

    if (full) {
      return date.toLocaleString("fa-IR", {
        year: "numeric",
        month: "long",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    }
    return date.toLocaleDateString("fa-IR");
  } catch {
    return dateString;
  }
}

function getStatusText(status) {
  const statusMap = {
    pending: "⏳ در انتظار",
    reviewed: "👁️ بررسی شده",
    completed: "✅ تکمیل شده",
  };
  return statusMap[status] || status || "⏳ در انتظار";
}

// بارگیری اولیه
document.addEventListener("DOMContentLoaded", () => {
  // کلیک بیرون از مودال برای بستن
  window.onclick = function (event) {
    const modal = document.getElementById("detailsModal");
    if (event.target === modal) {
      closeModal();
    }
  };

  // کلید ESC برای بستن مودال
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeModal();
    }
  });

  // تایپ در فیلد پسورد با Enter
  document
    .getElementById("password")
    .addEventListener("keypress", function (event) {
      if (event.key === "Enter") {
        login();
      }
    });
});
