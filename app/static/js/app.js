document.addEventListener('DOMContentLoaded', () => {
    const categoryTabsContainer = document.getElementById('category-tabs');
    const menuContainer = document.getElementById('menu-container');

    let allItems = [];
    let allCategories = [];

    // Fetches all data from the backend API
    async function fetchData() {
        try {
            const [categoriesRes, itemsRes] = await Promise.all([
                fetch('/api/categories'),
                fetch('/api/menu-items')
            ]);

            if (!categoriesRes.ok || !itemsRes.ok) {
                throw new Error('Failed to fetch data from the server.');
            }

            allCategories = await categoriesRes.json();
            allItems = await itemsRes.json();

            renderCategories();
            renderMenuItems(allItems); // Display all items initially
        } catch (error) {
            console.error('Error fetching data:', error);
            menuContainer.innerHTML = '<p>خطا در بارگذاری منو. لطفا دوباره تلاش کنید.</p>';
        }
    }

    // Renders the category tabs
    function renderCategories() {
        // "All" tab
        const allTab = document.createElement('button');
        allTab.className = 'category-tab active';
        allTab.textContent = 'همه';
        allTab.dataset.categoryId = 'all';
        categoryTabsContainer.appendChild(allTab);

        // Individual category tabs
        allCategories.forEach(category => {
            const tab = document.createElement('button');
            tab.className = 'category-tab';
            tab.textContent = category.name;
            tab.dataset.categoryId = category.id;
            categoryTabsContainer.appendChild(tab);
        });

        // Add event listeners to tabs
        categoryTabsContainer.addEventListener('click', handleCategoryClick);
    }

    // Renders the menu item cards
    function renderMenuItems(items) {
        menuContainer.innerHTML = ''; // Clear existing items
        if (items.length === 0) {
            menuContainer.innerHTML = '<p>موردی در این دسته یافت نشد.</p>';
            return;
        }

        items.forEach(item => {
            const card = document.createElement('div');
            card.className = 'menu-item-card';
            card.dataset.categoryId = item.category_id;

            // Format price with commas
            const formattedPrice = item.price.toLocaleString('fa-IR');

            card.innerHTML = `
                <img src="${item.image_url}" alt="${item.name}" class="item-image" onerror="this.onerror=null;this.src='/static/uploads/placeholder.png';">
                <div class="item-details">
                    <h3 class="item-name">${item.name}</h3>
                    <p class="item-description">${item.description}</p>
                    <p class="item-price">${formattedPrice} تومان</p>
                </div>
            `;
            menuContainer.appendChild(card);
        });
    }

    // Handles clicking on a category tab
    function handleCategoryClick(event) {
        if (event.target.classList.contains('category-tab')) {
            const selectedCategoryId = event.target.dataset.categoryId;

            // Update active tab style
            document.querySelectorAll('.category-tab').forEach(tab => {
                tab.classList.remove('active');
            });
            event.target.classList.add('active');

            // Filter and render items
            if (selectedCategoryId === 'all') {
                renderMenuItems(allItems);
            } else {
                const filteredItems = allItems.filter(item => item.category_id == selectedCategoryId);
                renderMenuItems(filteredItems);
            }
        }
    }

    // Initial data fetch
    fetchData();
});
