#!/usr/bin/env python3
"""Patch the HTML to replace DIGEST_DATA references with currentDigest"""
import re

with open('C:/hermes-ai/digest-site/index.html', 'r') as f:
    content = f.read()

# Replace renderHistorySidebar function
old_history = """        // 2. Render History Sidebar Links
        function renderHistorySidebar() {
            const historyList = document.getElementById('history-list');
            historyList.innerHTML = '';
            
            Object.keys(DIGEST_DATA).forEach(date => {
                const item = DIGEST_DATA[date];
                const isActive = date === currentActiveDate;
                
                const btn = document.createElement('button');
                btn.className = `sidebar-date-btn w-full flex flex-col items-start gap-1 p-3 rounded-lg text-left transition-all duration-300 ${
                    isActive 
                    ? 'bg-gold-500/10 border border-gold-500/30 text-white' 
                    : 'bg-neutral-900/30 border border-neutral-900 text-neutral-400 hover:text-white hover:border-neutral-800'
                }`;
                btn.dataset.date = date;
                btn.onclick = () => {
                    document.querySelectorAll('.sidebar-date-btn').forEach(b => {
                        b.classList.remove('bg-gold-500/10', 'border-gold-500/30', 'text-white');
                        b.classList.add('bg-neutral-900/30', 'border-neutral-900', 'text-neutral-400');
                    });
                    btn.classList.remove('bg-neutral-900/30', 'border-neutral-900', 'text-neutral-400');
                    btn.classList.add('bg-gold-500/10', 'border-gold-500/30', 'text-white');
                    
                    selectDate(date);
                };
                
                const dateTitle = document.createElement('span');
                dateTitle.className = 'font-mono text-xs font-semibold tracking-wide';
                dateTitle.textContent = item.dateLabel;
                btn.appendChild(dateTitle);
                
                const descSnippet = document.createElement('span');
                descSnippet.className = 'font-sans text-[10px] text-neutral-500 line-clamp-1';
                descSnippet.textContent = item.news[0]?.title || 'AI Ecosystem intelligence';
                btn.appendChild(descSnippet);
                
                historyList.appendChild(btn);
            });
        }"""

new_history = """        // 2. Render History Sidebar Links
        function renderHistorySidebar() {
            const historyList = document.getElementById('history-list');
            historyList.innerHTML = '';
            
            // Show last 7 days
            const today = new Date();
            for (let i = 0; i < 7; i++) {
                const d = new Date(today);
                d.setDate(d.getDate() - i);
                const dateStr = d.toISOString().split('T')[0];
                const dateLabel = d.toLocaleDateString('en-US', { 
                    month: 'short', day: 'numeric', year: 'numeric' 
                });
                
                const btn = document.createElement('button');
                const isActive = dateStr === currentActiveDate || (i === 0);
                btn.className = `sidebar-date-btn w-full flex flex-col items-start gap-1 p-3 rounded-lg text-left transition-all duration-300 ${
                    isActive 
                    ? 'bg-gold-500/10 border border-gold-500/30 text-white' 
                    : 'bg-neutral-900/30 border border-neutral-900 text-neutral-400 hover:text-white hover:border-neutral-800'
                }`;
                btn.dataset.date = dateStr;
                btn.onclick = () => {
                    document.querySelectorAll('.sidebar-date-btn').forEach(b => {
                        b.classList.remove('bg-gold-500/10', 'border-gold-500/30', 'text-white');
                        b.classList.add('bg-neutral-900/30', 'border-neutral-900', 'text-neutral-400');
                    });
                    btn.classList.remove('bg-neutral-900/30', 'border-neutral-900', 'text-neutral-400');
                    btn.classList.add('bg-gold-500/10', 'border-gold-500/30', 'text-white');
                    
                    showToast(`Viewing ${dateLabel} digest`, "info");
                };
                
                const dateTitle = document.createElement('span');
                dateTitle.className = 'font-mono text-xs font-semibold tracking-wide';
                dateTitle.textContent = dateLabel;
                btn.appendChild(dateTitle);
                
                const descSnippet = document.createElement('span');
                descSnippet.className = 'font-sans text-[10px] text-neutral-500 line-clamp-1';
                descSnippet.textContent = currentDigest?.news?.[0]?.title || 'AI Ecosystem intelligence';
                btn.appendChild(descSnippet);
                
                historyList.appendChild(btn);
            }
        }"""

content = content.replace(old_history, new_history)

# Replace selectDate function - find and replace the entire function
old_select_start = "        // 3. Selection Date Action"
old_select_end = """            showToast(`Loaded digest for ${DIGEST_DATA[date].dateLabel}`, "info");
        }
"""
# Find the function body
select_pattern = re.compile(
    r'        // 3\. Selection Date Action.*?showToast\(`Loaded digest.*?`, "info"\);\s*\}\s*',
    re.DOTALL
)

new_select = """        // 3. Selection Date Action (simplified for API-driven data)
        function selectDate(date) {
            currentActiveDate = date;
            document.getElementById('global-search').value = '';
            renderNews(date);
        }
"""

content = select_pattern.sub(new_select, content)

# Replace renderNews data source
content = content.replace(
    "const newsList = DIGEST_DATA[date].news;",
    "const newsList = currentDigest ? currentDigest.news : [];"
)

# Replace breaking alert reference
content = content.replace(
    "const alerts = DIGEST_DATA[currentActiveDate].alerts;",
    "const alerts = currentDigest ? currentDigest.alerts : [];"
)

# Replace the special date check
content = content.replace(
    'if (date === "2026-08-21") {',
    'if (false) {'
)

# Now add initData() call to the DOMContentLoaded handler
# Find the existing DOMContentLoaded
old_dom = """        // Auto-update timestamp on load
        document.addEventListener('DOMContentLoaded', function() {
"""
new_dom = """        // Auto-update timestamp on load
        document.addEventListener('DOMContentLoaded', function() {
            // Initialize data from API
            initData();
"""
content = content.replace(old_dom, new_dom)

with open('C:/hermes-ai/digest-site/index.html', 'w') as f:
    f.write(content)

# Verify no more DIGEST_DATA references
remaining = re.findall(r'DIGEST_DATA', content)
print(f"Remaining DIGEST_DATA references: {len(remaining)}")
print("Patch completed successfully")