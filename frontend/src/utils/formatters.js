export function formatDateTime(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatShortDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export const CATEGORIES = [
  "Order & Delivery",
  "Payment & Billing",
  "Account & Login",
  "Refund & Cancellation",
  "Technical Support",
  "Product Information",
  "General Inquiry",
  "Customer Complaint",
  "Security & Fraud",
  "Other",
];

export const SOLUTIONS = ["AI Chatbot", "Rule-Based Automation", "Human Support"];
export const PRIORITIES = ["Low", "Medium", "High", "Critical"];
export const ESCALATION_STATUSES = ["Pending", "In Review", "Assigned", "Resolved", "Closed"];
export const SOURCES = ["Website", "Email", "Live Chat", "Mobile App", "Phone"];
export const RESPONSE_STYLES = ["Professional", "Friendly", "Formal", "Apologetic"];
