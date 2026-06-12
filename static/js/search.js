/**
 * HomeHunt Live Search, Filter, Sort, and Pagination Client-side Engine
 */

document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('search-input');
    const filterType = document.getElementById('filter-type');
    const filterPrice = document.getElementById('filter-price');
    const filterRooms = document.getElementById('filter-rooms');
    const sortSelect = document.getElementById('sort-select');
    const container = document.getElementById('properties-container');
    const paginationContainer = document.getElementById('pagination-container');
    const noResults = document.getElementById('no-results');

    if (!container) return; // Not on listings page

    // Fetch all cards initially and store their references and initial order
    const cardElements = Array.from(container.getElementsByClassName('property-card-col'));
    const itemsPerPage = 6;
    let currentPage = 1;
    let filteredCards = [...cardElements];

    function filterAndSortProperties() {
        const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
        const typeValue = filterType ? filterType.value.toLowerCase() : 'any';
        const priceValue = filterPrice ? filterPrice.value : 'any';
        const roomsValue = filterRooms ? filterRooms.value : 'any';
        const sortValue = sortSelect ? sortSelect.value : 'latest';

        // 1. Filter
        filteredCards = cardElements.filter(card => {
            const title = card.getAttribute('data-title') || '';
            const location = card.getAttribute('data-location') || '';
            const type = card.getAttribute('data-type') || '';
            const price = parseFloat(card.getAttribute('data-price')) || 0;
            const rooms = parseInt(card.getAttribute('data-rooms')) || 0;

            // Search query match (title or location or type)
            const matchesSearch = query === '' || 
                                  title.includes(query) || 
                                  location.includes(query) || 
                                  type.includes(query);

            // House Type match
            const matchesType = typeValue === 'any' || type === typeValue;

            // Bedrooms match
            let matchesRooms = true;
            if (roomsValue !== 'any') {
                if (roomsValue === '4+') {
                    matchesRooms = rooms >= 4;
                } else {
                    matchesRooms = rooms === parseInt(roomsValue);
                }
            }

            // Rent Range match
            let matchesPrice = true;
            if (priceValue !== 'any') {
                if (priceValue === '0-10000') {
                    matchesPrice = price <= 10000;
                } else if (priceValue === '10000-25000') {
                    matchesPrice = price > 10000 && price <= 25000;
                } else if (priceValue === '25000-50000') {
                    matchesPrice = price > 25000 && price <= 50000;
                } else if (priceValue === '50000+') {
                    matchesPrice = price > 50000;
                }
            }

            return matchesSearch && matchesType && matchesRooms && matchesPrice;
        });

        // 2. Sort
        filteredCards.sort((a, b) => {
            const priceA = parseFloat(a.getAttribute('data-price')) || 0;
            const priceB = parseFloat(b.getAttribute('data-price')) || 0;
            const idA = parseInt(a.getAttribute('data-id')) || 0;
            const idB = parseInt(b.getAttribute('data-id')) || 0;

            if (sortValue === 'price-asc') {
                return priceA - priceB;
            } else if (sortValue === 'price-desc') {
                return priceB - priceA;
            } else {
                // 'latest' - sort by ID descending (which reflects creation order)
                return idB - idA;
            }
        });

        // 3. Reset to page 1 on search/filter changes
        currentPage = 1;
        
        renderListings();
    }

    function renderListings() {
        // Clear container
        container.innerHTML = '';

        if (filteredCards.length === 0) {
            if (noResults) noResults.classList.remove('d-none');
            if (paginationContainer) paginationContainer.innerHTML = '';
            return;
        }

        if (noResults) noResults.classList.add('d-none');

        // Calculate pagination indices
        const totalItems = filteredCards.length;
        const totalPages = Math.ceil(totalItems / itemsPerPage);
        const startIndex = (currentPage - 1) * itemsPerPage;
        const endIndex = Math.min(startIndex + itemsPerPage, totalItems);

        // Append active page elements to container
        for (let i = startIndex; i < endIndex; i++) {
            container.appendChild(filteredCards[i]);
        }

        // Render pagination buttons
        renderPagination(totalPages);
    }

    function renderPagination(totalPages) {
        if (!paginationContainer) return;
        paginationContainer.innerHTML = '';

        if (totalPages <= 1) return;

        const nav = document.createElement('nav');
        const ul = document.createElement('ul');
        ul.className = 'pagination pagination-custom justify-content-center mt-4';

        // Previous button
        const prevLi = document.createElement('li');
        prevLi.className = `page-item ${currentPage === 1 ? 'disabled' : ''}`;
        const prevLink = document.createElement('a');
        prevLink.className = 'page-link';
        prevLink.href = '#';
        prevLink.innerHTML = '&laquo;';
        prevLink.addEventListener('click', function(e) {
            e.preventDefault();
            if (currentPage > 1) {
                currentPage--;
                renderListings();
                window.scrollTo({ top: container.offsetTop - 120, behavior: 'smooth' });
            }
        });
        prevLi.appendChild(prevLink);
        ul.appendChild(prevLi);

        // Page numbers
        for (let page = 1; page <= totalPages; page++) {
            const li = document.createElement('li');
            li.className = `page-item ${currentPage === page ? 'active' : ''}`;
            const link = document.createElement('a');
            link.className = 'page-link';
            link.href = '#';
            link.textContent = page;
            link.addEventListener('click', function(e) {
                e.preventDefault();
                currentPage = page;
                renderListings();
                window.scrollTo({ top: container.offsetTop - 120, behavior: 'smooth' });
            });
            li.appendChild(link);
            ul.appendChild(li);
        }

        // Next button
        const nextLi = document.createElement('li');
        nextLi.className = `page-item ${currentPage === totalPages ? 'disabled' : ''}`;
        const nextLink = document.createElement('a');
        nextLink.className = 'page-link';
        nextLink.href = '#';
        nextLink.innerHTML = '&raquo;';
        nextLink.addEventListener('click', function(e) {
            e.preventDefault();
            if (currentPage < totalPages) {
                currentPage++;
                renderListings();
                window.scrollTo({ top: container.offsetTop - 120, behavior: 'smooth' });
            }
        });
        nextLi.appendChild(nextLink);
        ul.appendChild(nextLi);

        nav.appendChild(ul);
        paginationContainer.appendChild(nav);
    }

    // Attach Event Listeners
    if (searchInput) searchInput.addEventListener('input', filterAndSortProperties);
    if (filterType) filterType.addEventListener('change', filterAndSortProperties);
    if (filterPrice) filterPrice.addEventListener('change', filterAndSortProperties);
    if (filterRooms) filterRooms.addEventListener('change', filterAndSortProperties);
    if (sortSelect) sortSelect.addEventListener('change', filterAndSortProperties);

    // Initial render
    filterAndSortProperties();
});
