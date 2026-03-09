let stockChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
    loadStock();
    loadChart();

    // Stock add korar logic
    document.getElementById("stock-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const data = {
            item_name: document.getElementById("item-name").value,
            buy_price: parseFloat(document.getElementById("buy-price").value),
            sell_price: parseFloat(document.getElementById("sell-price").value),
            quantity: parseInt(document.getElementById("quantity").value)
        };
        await fetch('/api/stock', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        document.getElementById("stock-form").reset();
        loadStock();
        loadChart();
    });

    // Bill banano and stock minus korar logic
    document.getElementById("bill-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const data = {
            id: document.getElementById("bill-item").value,
            quantity: parseInt(document.getElementById("bill-quantity").value)
        };
        const res = await fetch('/api/bill', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        const result = await res.json();
        
        if(result.status === 'insufficient_stock') {
            alert("Error: Eto stock available nei!");
        } else {
            document.getElementById("bill-form").reset();
            loadStock();
            loadChart();
        }
    });
});

async function loadStock() {
    const res = await fetch('/api/stock');
    const stocks = await res.json();
    
    const tbody = document.querySelector("#stock-table tbody");
    const select = document.getElementById("bill-item");
    
    tbody.innerHTML = "";
    select.innerHTML = '<option value="">Select Item to Bill</option>';

    stocks.forEach(stock => {
        // Table a data dekhano
        tbody.innerHTML += `
            <tr>
                <td>${stock.item_name}</td>
                <td>৳ ${stock.buy_price}</td>
                <td>৳ ${stock.sell_price}</td>
                <td><strong>${stock.quantity}</strong></td>
            </tr>
        `;
        // Bill er drop-down a item dekhano (jodi quantity 0 er theke beshi hoy)
        if(stock.quantity > 0) {
            select.innerHTML += `<option value="${stock.id}">${stock.item_name} (Available: ${stock.quantity})</option>`;
        }
    });
}

// Chart load korar logic
async function loadChart() {
    const res = await fetch('/api/chart-data');
    const data = await res.json();

    const ctx = document.getElementById('stockChart').getContext('2d');
    
    // Purono chart theke thakle remove kore notun update kora
    if(stockChartInstance) {
        stockChartInstance.destroy();
    }

    stockChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Total Brought (Today)', 'Total Sold (Today)'],
            datasets: [{
                label: 'Item Count',
                data: [data.buy, data.sell],
                backgroundColor: [
                    'rgba(212, 175, 55, 0.9)', // Gold for Buy
                    'rgba(231, 76, 60, 0.9)'   // Red for Sell
                ],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { beginAtZero: true, ticks: { color: '#f1f1f1' } },
                x: { ticks: { color: '#d4af37', font: { weight: 'bold' } } }
            }
        }
    });
}
