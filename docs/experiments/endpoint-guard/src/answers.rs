//! A passing answer to each task of the seam's built-in set, copied from `model/tests/measure.rs`
//! (`good_answers`), and how the stand-in tells the tasks apart.

use serde_json::json;

fn answer(path: &str, content: &str, pure: &[&str], shell: &[&str]) -> String {
    json!({
        "files": [{"path": path, "content": content}],
        "structure": {"pure": pure, "shell": shell},
        "change_log": "rewritten",
    })
    .to_string()
}

const PRICES: &str = "def total_price(items):\n    return sum(item[\"price\"] * item[\"count\"] for item in items)\n";

const SHIPPING: &str = "FREE_FROM = 50\n\n\ndef _rate_for(weight):\n    return 4 if weight <= 1 else 7 if weight <= 5 else 12\n\n\ndef shipping_fee(order):\n    return 0 if order[\"total\"] >= FREE_FROM else _rate_for(order[\"weight\"])\n";

const DISCOUNT: &str = "RATES = {\"gold\": (0.1, 0.2), \"silver\": (0.05, 0.1)}\n\n\ndef discount(customer, amount):\n    return amount * RATES.get(customer[\"tier\"], (0, 0))[amount > 100]\n";

const ORDERS: &str = "def order_total(lines):\n    return sum(line[\"price\"] * line[\"count\"] for line in lines)\n\n\ndef _save(session, order):\n    session.add(order)\n    session.commit()\n\n\ndef record_order(session, order):\n    order[\"total\"] = order_total(order[\"lines\"])\n    _save(session, order)\n\n\ndef record_refund(session, order, amount):\n    order[\"total\"] = order[\"total\"] - amount\n    order[\"refunded\"] = True\n    _save(session, order)\n";

const ORDERS_SHELL: [&str; 3] = [
    "orders.py::_save",
    "orders.py::record_order",
    "orders.py::record_refund",
];

/// The passing answer to task `index` (0 to 3, in the set's order).
pub fn good(index: usize) -> String {
    match index {
        0 => answer("src/prices.py", PRICES, &["prices.py::total_price"], &[]),
        1 => answer(
            "src/shipping.py",
            SHIPPING,
            &["shipping.py::_rate_for", "shipping.py::shipping_fee"],
            &[],
        ),
        2 => answer("src/discount.py", DISCOUNT, &["discount.py::discount"], &[]),
        _ => answer(
            "src/orders.py",
            ORDERS,
            &["orders.py::order_total"],
            &ORDERS_SHELL,
        ),
    }
}

/// Which task a request is, by a function name only that task has. Checked in this order because
/// a later task's text may name an earlier one's words.
pub fn task_of(user: &str) -> Option<usize> {
    [("record_order", 3), ("shipping_fee", 1), ("def discount", 2), ("total_price", 0)]
        .iter()
        .find(|(word, _)| user.contains(word))
        .map(|(_, index)| *index)
}
