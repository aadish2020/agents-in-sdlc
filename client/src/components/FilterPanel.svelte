<script lang="ts">
    interface Category {
        id: number;
        name: string;
        description: string;
    }

    interface Publisher {
        id: number;
        name: string;
        description: string;
    }

    interface FilterPanelProps {
        selectedCategoryId?: number | null;
        selectedPublisherId?: number | null;
        onFilterChange: (categoryId: number | null, publisherId: number | null) => void;
    }

    let { 
        selectedCategoryId = $bindable(null), 
        selectedPublisherId = $bindable(null), 
        onFilterChange 
    }: FilterPanelProps = $props();

    let categories = $state<Category[]>([]);
    let publishers = $state<Publisher[]>([]);
    let loading = $state(true);
    let error = $state<string | null>(null);

    // Local state for filter selections
    let localCategoryId = $state<number | null>(selectedCategoryId ?? null);
    let localPublisherId = $state<number | null>(selectedPublisherId ?? null);

    const fetchFilterOptions = async () => {
        loading = true;
        error = null;
        
        try {
            const [categoriesRes, publishersRes] = await Promise.all([
                fetch('/api/categories'),
                fetch('/api/publishers')
            ]);

            if (categoriesRes.ok && publishersRes.ok) {
                categories = await categoriesRes.json();
                publishers = await publishersRes.json();
            } else {
                error = 'Failed to load filter options';
            }
        } catch (err) {
            error = `Error: ${err instanceof Error ? err.message : String(err)}`;
        } finally {
            loading = false;
        }
    };

    // Fetch filter options on mount
    $effect(() => {
        fetchFilterOptions();
    });

    const handleCategoryChange = (event: Event) => {
        const value = (event.target as HTMLSelectElement).value;
        localCategoryId = value === '' ? null : parseInt(value, 10);
        applyFilters();
    };

    const handlePublisherChange = (event: Event) => {
        const value = (event.target as HTMLSelectElement).value;
        localPublisherId = value === '' ? null : parseInt(value, 10);
        applyFilters();
    };

    const applyFilters = () => {
        onFilterChange(localCategoryId, localPublisherId);
    };

    const clearFilters = () => {
        localCategoryId = null;
        localPublisherId = null;
        applyFilters();
    };

    // Derived state to check if any filters are applied
    let hasActiveFilters = $derived(localCategoryId !== null || localPublisherId !== null);
</script>

<div class="bg-slate-800 rounded-lg p-6 mb-6" data-testid="filter-panel">
    <h3 class="text-xl font-medium mb-4 text-slate-100">Filter Games</h3>
    
    {#if loading}
        <p class="text-slate-400">Loading filters...</p>
    {:else if error}
        <p class="text-red-400">{error}</p>
    {:else}
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- Category Filter -->
            <div>
                <label for="category-filter" class="block text-sm font-medium text-slate-300 mb-2">
                    Category
                </label>
                <select
                    id="category-filter"
                    class="w-full bg-slate-700 border border-slate-600 text-slate-100 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={localCategoryId ?? ''}
                    onchange={handleCategoryChange}
                    data-testid="category-filter"
                >
                    <option value="">All Categories</option>
                    {#each categories as category (category.id)}
                        <option value={category.id}>{category.name}</option>
                    {/each}
                </select>
            </div>

            <!-- Publisher Filter -->
            <div>
                <label for="publisher-filter" class="block text-sm font-medium text-slate-300 mb-2">
                    Publisher
                </label>
                <select
                    id="publisher-filter"
                    class="w-full bg-slate-700 border border-slate-600 text-slate-100 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={localPublisherId ?? ''}
                    onchange={handlePublisherChange}
                    data-testid="publisher-filter"
                >
                    <option value="">All Publishers</option>
                    {#each publishers as publisher (publisher.id)}
                        <option value={publisher.id}>{publisher.name}</option>
                    {/each}
                </select>
            </div>
        </div>

        <!-- Clear Filters Button -->
        {#if hasActiveFilters}
            <div class="mt-4">
                <button
                    onclick={clearFilters}
                    class="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-slate-100 rounded-lg transition-colors"
                    data-testid="clear-filters-button"
                >
                    Clear Filters
                </button>
            </div>
        {/if}
    {/if}
</div>
