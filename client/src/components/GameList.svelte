<script lang="ts">
    import GameCard from "./GameCard.svelte";
    import LoadingSkeleton from "./LoadingSkeleton.svelte";
    import ErrorMessage from "./ErrorMessage.svelte";
    import EmptyState from "./EmptyState.svelte";
    import FilterPanel from "./FilterPanel.svelte";

    interface Game {
        id: number;
        title: string;
        description: string;
        publisher?: { id: number; name: string };
        category?: { id: number; name: string };
    }

    let { games = $bindable([]) }: { games?: Game[] } = $props();
    let loading = $state(true);
    let error = $state<string | null>(null);
    let selectedCategoryId = $state<number | null>(null);
    let selectedPublisherId = $state<number | null>(null);

    const fetchGames = async () => {
        loading = true;
        error = null;
        
        try {
            // Build query string with filters
            const params = new URLSearchParams();
            if (selectedCategoryId !== null) {
                params.append('category_id', selectedCategoryId.toString());
            }
            if (selectedPublisherId !== null) {
                params.append('publisher_id', selectedPublisherId.toString());
            }
            
            const url = `/api/games${params.toString() ? `?${params.toString()}` : ''}`;
            const response = await fetch(url);
            
            if(response.ok) {
                games = await response.json();
            } else {
                error = `Failed to fetch data: ${response.status} ${response.statusText}`;
            }
        } catch (err) {
            error = `Error: ${err instanceof Error ? err.message : String(err)}`;
        } finally {
            loading = false;
        }
    };

    // Fetch games when component mounts or filters change
    $effect(() => {
        fetchGames();
    });

    const handleFilterChange = (categoryId: number | null, publisherId: number | null) => {
        selectedCategoryId = categoryId;
        selectedPublisherId = publisherId;
    };

    // Update URL with filter parameters for sharing/bookmarking
    $effect(() => {
        const params = new URLSearchParams();
        if (selectedCategoryId !== null) {
            params.append('category', selectedCategoryId.toString());
        }
        if (selectedPublisherId !== null) {
            params.append('publisher', selectedPublisherId.toString());
        }
        
        const newUrl = `${window.location.pathname}${params.toString() ? `?${params.toString()}` : ''}`;
        window.history.replaceState({}, '', newUrl);
    });
</script>

<div>
    <FilterPanel 
        selectedCategoryId={selectedCategoryId} 
        selectedPublisherId={selectedPublisherId} 
        onFilterChange={handleFilterChange}
    />

    <h2 class="text-2xl font-medium mb-6 text-slate-100">Featured Games</h2>
    
    {#if loading}
        <LoadingSkeleton count={6} />
    {:else if error}
        <ErrorMessage error={error} />
    {:else if games.length === 0}
        <EmptyState message="No games match the selected filters." />
    {:else}
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="games-grid">
            {#each games as game (game.id)}
                <GameCard {game} />
            {/each}
        </div>
    {/if}
</div>
