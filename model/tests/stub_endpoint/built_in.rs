//! A passing answer to each task of the seam's built-in set, and how a stub
//! tells the tasks apart by their requests.

use serde_json::json;

pub fn answer(path: &str, content: &str, pure: &[&str], shell: &[&str]) -> String {
    json!({
        "files": [{"path": path, "content": content}],
        "structure": {"pure": pure, "shell": shell},
        "change_log": "rewritten",
    })
    .to_string()
}

pub const PRICES: &str = "def total_price(items):\n    return sum(item[\"price\"] * item[\"count\"] for item in items)\n";

pub const SHIPPING: &str = "FREE_FROM = 50\n\n\ndef _rate_for(weight):\n    return 4 if weight <= 1 else 7 if weight <= 5 else 12\n\n\ndef shipping_fee(order):\n    return 0 if order[\"total\"] >= FREE_FROM else _rate_for(order[\"weight\"])\n";

pub const DISCOUNT: &str = "RATES = {\"gold\": (0.1, 0.2), \"silver\": (0.05, 0.1)}\n\n\ndef discount(customer, amount):\n    return amount * RATES.get(customer[\"tier\"], (0, 0))[amount > 100]\n";

pub const ORDERS: &str = "def order_total(lines):\n    return sum(line[\"price\"] * line[\"count\"] for line in lines)\n\n\ndef _save(session, order):\n    session.add(order)\n    session.commit()\n\n\ndef record_order(session, order):\n    order[\"total\"] = order_total(order[\"lines\"])\n    _save(session, order)\n\n\ndef record_refund(session, order, amount):\n    order[\"total\"] = order[\"total\"] - amount\n    order[\"refunded\"] = True\n    _save(session, order)\n";

pub const ORDERS_SHELL: [&str; 3] = [
    "orders.py::_save",
    "orders.py::record_order",
    "orders.py::record_refund",
];

/// An answer that passes, for each task of the built-in set in its order.
pub fn good_answers() -> [String; 4] {
    [
        answer("src/prices.py", PRICES, &["prices.py::total_price"], &[]),
        answer(
            "src/shipping.py",
            SHIPPING,
            &["shipping.py::_rate_for", "shipping.py::shipping_fee"],
            &[],
        ),
        answer("src/discount.py", DISCOUNT, &["discount.py::discount"], &[]),
        answer(
            "src/orders.py",
            ORDERS,
            &["orders.py::order_total"],
            &ORDERS_SHELL,
        ),
    ]
}

/// The passing answer to the task a request is, known by a function name
/// only that task has. Checked in this order because a later task's text may
/// name an earlier one's words.
pub fn good_for(user: &str) -> Option<String> {
    [
        ("record_order", 3),
        ("shipping_fee", 1),
        ("def discount", 2),
        ("total_price", 0),
    ]
    .iter()
    .find(|(word, _)| user.contains(word))
    .map(|(_, index)| good_answers()[*index].clone())
}
