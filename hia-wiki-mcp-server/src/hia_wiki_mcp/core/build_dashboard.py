import argparse
import json
import html as html_lib
from pathlib import Path
from datetime import datetime
from .export_memory_state import export_state

def build_dashboard_full(wiki_dir: str) -> str:
    """Exports memory state and generates the dashboard.html"""
    wiki_path = Path(wiki_dir).resolve()
    # 1. Export state
    export_state(str(wiki_path))
    
    # 2. Build dashboard
    state_file = wiki_path / "memory_state.json"
    out_file = wiki_path / "dashboard.html"
    generate_html(state_file, out_file)
    return str(out_file)

def generate_html(state_file: Path, out_file: Path):
    if not state_file.exists():
        print(f"Error: {state_file} not found. Run export_memory_state.py first.")
        return
        
    wiki_path = state_file.parent
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
        
    stats = state.get('stats', {})
    needs_review = state.get('needs_review', {})
    inventory = state.get('context_inventory', {})
    
    # Calculate chart colors and percentages
    total_inventory_files = sum(data['total'] for data in inventory.values()) if inventory else 1
    
    # Predefined color palette for chart (repeats if more tags)
    palette = [
        "#D97757", "#1864AB", "#F08C00", "#788C5D", "#845EF7",
        "#20C997", "#FA5252", "#FD7E14", "#FCC419", "#339AF0"
    ]
    
    tag_colors = {}
    chart_bars = ""
    color_idx = 0
    
    # Sort inventory by total files descending for the chart
    sorted_inventory = sorted(inventory.items(), key=lambda x: x[1]['total'], reverse=True)
    
    for tag, data in sorted_inventory:
        tag_colors[tag] = palette[color_idx % len(palette)]
        color_idx += 1
        pct = (data['total'] / total_inventory_files) * 100 if total_inventory_files > 0 else 0
        chart_bars += f'<div class="chart-segment" style="width: {pct}%; background-color: {tag_colors[tag]};" title="#{tag}: {data["total"]} files ({pct:.1f}%)"></div>\n'
    
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hia Wiki - Memory Dashboard</title>
<link id="favicon" rel="icon" type="image/png" href="logo.png">
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown.min.css">
<style>
  :root {{
    --ivory:  #FAF9F5;
    --paper:  #FFFFFF;
    --slate:  #141413;
    --clay:   #D97757;
    --clay-d: #B85C3E;
    --oat:    #E3DACC;
    --olive:  #788C5D;
    --g100:   #F0EEE6;
    --g200:   #E6E3DA;
    --g300:   #D1CFC5;
    --g500:   #87867F;
    --g700:   #3D3D3A;
    --serif: ui-serif, Georgia, "Times New Roman", Times, serif;
    --sans: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    --mono: ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;
    
    --hot-color: #E03131;
    --warm-color: #F08C00;
    --cold-color: #1864AB;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--ivory);
    color: var(--slate);
    font-family: var(--sans);
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
    padding: 40px;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}

  header.masthead {{
    padding: 20px 0 40px;
    border-bottom: 1.5px solid var(--g300);
    margin-bottom: 40px;
  }}
  .eyebrow {{
    font-family: var(--mono);
    font-size: 12px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--g500);
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .eyebrow::before {{ content: ""; width: 24px; height: 1.5px; background: var(--clay); }}
  
  h1 {{
    font-family: var(--serif);
    font-weight: 500;
    font-size: clamp(32px, 4vw, 48px);
    line-height: 1.1;
    margin: 0 0 8px;
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  .logo-img {{
    width: 48px;
    height: 48px;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  }}
  
  .stats-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin-bottom: 60px;
  }}
  
  .stat-card {{
    background: var(--paper);
    border: 1.5px solid var(--g300);
    border-radius: 14px;
    padding: 24px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.02);
  }}
  .stat-card .label {{ font-family: var(--mono); font-size: 12px; color: var(--g500); text-transform: uppercase; }}
  .stat-card .val {{ font-family: var(--serif); font-size: 36px; font-weight: 500; margin-top: 8px; }}
  
  .stat-card.hot .val {{ color: var(--hot-color); }}
  .stat-card.warm .val {{ color: var(--warm-color); }}
  .stat-card.cold .val {{ color: var(--cold-color); }}
  .stat-card.review .val {{ color: var(--clay); }}
  
  .sec-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    flex-wrap: wrap;
    gap: 16px;
  }}
  .sec-head h2 {{
    font-family: var(--serif);
    font-weight: 500;
    font-size: 27px;
    margin: 0;
  }}
  
  /* Toolbar */
  .toolbar {{
    display: flex;
    gap: 16px;
    align-items: center;
    flex-wrap: wrap;
    background: var(--paper);
    padding: 12px 20px;
    border-radius: 12px;
    border: 1.5px solid var(--g300);
    margin-bottom: 24px;
  }}
  .search-box {{
    padding: 8px 16px;
    border: 1.5px solid var(--g300);
    border-radius: 8px;
    font-family: var(--sans);
    font-size: 14px;
    width: 300px;
    outline: none;
  }}
  .search-box:focus {{ border-color: var(--slate); }}
  
  .filters {{
    display: flex;
    gap: 8px;
  }}
  .filter-btn {{
    padding: 6px 14px;
    border: 1.5px solid var(--g300);
    border-radius: 99px;
    background: transparent;
    font-family: var(--mono);
    font-size: 12px;
    font-weight: 600;
    color: var(--g500);
    cursor: pointer;
    transition: all 0.2s ease;
  }}
  .filter-btn.active.hot {{ background: var(--hot-color); color: white; border-color: var(--hot-color); }}
  .filter-btn.active.warm {{ background: var(--warm-color); color: white; border-color: var(--warm-color); }}
  .filter-btn.active.cold {{ background: var(--cold-color); color: white; border-color: var(--cold-color); }}

  /* Chart Bar */
  .chart-container {{
    margin-bottom: 30px;
  }}
  .chart-bar {{
    display: flex;
    width: 100%;
    height: 12px;
    border-radius: 99px;
    overflow: hidden;
    background: var(--g200);
  }}
  .chart-segment {{
    height: 100%;
    transition: width 0.3s ease;
  }}

  /* Accordion Layout */
  .accordion-group {{
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-bottom: 60px;
  }}
  
  details.tag-accordion {{
    background: var(--paper);
    border: 1.5px solid var(--g300);
    border-radius: 12px;
    overflow: hidden;
    transition: border-color 0.2s ease;
  }}
  details.tag-accordion[open] {{
    border-color: var(--slate);
  }}
  
  summary.tag-summary {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    cursor: pointer;
    list-style: none;
    user-select: none;
  }}
  summary.tag-summary::-webkit-details-marker {{ display: none; }}
  summary.tag-summary:hover {{ background: var(--ivory); }}
  
  .tag-title-wrap {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .tag-color-dot {{
    width: 12px;
    height: 12px;
    border-radius: 50%;
  }}
  .tag-name {{
    font-family: var(--mono);
    font-weight: 600;
    font-size: 14px;
    color: var(--slate);
  }}
  
  .tag-stats-pill {{
    display: flex;
    gap: 12px;
    font-family: var(--sans);
    font-size: 13px;
    color: var(--g500);
    background: var(--ivory);
    padding: 6px 16px;
    border-radius: 99px;
    border: 1px solid var(--g200);
  }}
  .tag-stats-pill span.h {{ color: var(--hot-color); font-weight: 500; }}
  .tag-stats-pill span.w {{ color: var(--warm-color); font-weight: 500; }}
  .tag-stats-pill span.c {{ color: var(--cold-color); font-weight: 500; }}

  /* Scroll list inside details */
  .details-content {{
    padding: 0 20px 20px 20px;
    border-top: 1px solid var(--g200);
    background: var(--paper);
  }}
  .scroll-list {{
    max-height: 250px;
    overflow-y: auto;
    padding-top: 12px;
    padding-right: 8px;
  }}
  .scroll-list::-webkit-scrollbar {{ width: 6px; }}
  .scroll-list::-webkit-scrollbar-track {{ background: transparent; }}
  .scroll-list::-webkit-scrollbar-thumb {{ background: var(--g300); border-radius: 4px; }}
  
  .file-item {{
    font-size: 14px;
    margin-bottom: 8px;
    display: flex;
    flex-direction: column;
    border-bottom: 1px dashed var(--g200);
    padding-bottom: 8px;
  }}
  .file-item:last-child {{ border-bottom: none; }}
  
  .file-item .top {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .file-item .path {{ color: var(--slate); font-family: var(--mono); font-size: 13px; word-break: break-all; text-decoration: none; }}
  .file-item a.path:hover {{ color: var(--clay); text-decoration: underline; }}
  .file-item .date {{ color: var(--g500); font-size: 11px; white-space: nowrap; margin-left: 12px; }}
  .file-item .tier-badge {{
    display: inline-block;
    width: 8px; height: 8px; border-radius: 50%;
    margin-right: 6px;
  }}
  .file-item[data-tier="hot"] .tier-badge {{ background: var(--hot-color); }}
  .file-item[data-tier="warm"] .tier-badge {{ background: var(--warm-color); }}
  .file-item[data-tier="cold"] .tier-badge {{ background: var(--cold-color); }}
  
  .empty-msg {{
    font-size: 13px;
    color: var(--g500);
    font-style: italic;
    padding: 12px 0;
    display: none;
  }}

  /* Review Grid (Kept original styling for Action Required section) */
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 20px; margin-bottom: 60px; }}
  .card {{ display: flex; flex-direction: column; background: var(--paper); border: 1.5px solid var(--g300); border-radius: 14px; padding: 20px; }}
  .card-tag {{ font-family: var(--mono); font-size: 12px; background: var(--g100); padding: 4px 10px; border-radius: 999px; display: inline-block; margin-bottom: 12px; color: var(--slate); font-weight: 600; border: 1px solid var(--g300); }}

  /* Modal */
  .modal-overlay {{
    position: fixed; top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.5); backdrop-filter: blur(4px);
    display: none; align-items: center; justify-content: center;
    z-index: 1000; padding: 40px;
  }}
  .modal-overlay.active {{ display: flex; }}
  .modal-content {{
    background: var(--paper); border-radius: 16px;
    width: 100%; max-width: 900px; max-height: 90vh;
    display: flex; flex-direction: column;
    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
    overflow: hidden;
  }}
  .modal-header {{
    padding: 20px 30px; border-bottom: 1px solid var(--g300);
    display: flex; justify-content: space-between; align-items: center;
    background: var(--g100);
  }}
  .modal-title {{ font-family: var(--mono); font-weight: 600; font-size: 16px; color: var(--slate); }}
  .modal-close {{
    background: transparent; border: none; font-size: 24px;
    cursor: pointer; color: var(--g500); transition: color 0.2s;
  }}
  .modal-close:hover {{ color: var(--hot-color); }}
  .modal-body {{
    padding: 40px; overflow-y: auto; background: var(--paper);
  }}

</style>
</head>
<body>

<div class="wrap">
  <header class="masthead">
    <div class="eyebrow">Hia System</div>
    <h1><img id="mainLogo" src="logo.png" alt="Logo" class="logo-img"> Agent Memory <em>Dashboard</em></h1>
    <div style="margin-top: 10px; color: var(--g500); font-family: var(--mono); font-size: 13px;">
      Last Sync: {state.get('generated_at', '')[:16].replace('T', ' ')} | Total Size: {stats.get('total_size_kb', 0)} KB
    </div>
  </header>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="label">Total Files</div>
      <div class="val">{stats.get('total_files', 0)}</div>
    </div>
    <div class="stat-card hot">
      <div class="label">Hot Tier</div>
      <div class="val">{stats.get('hot', 0)}</div>
    </div>
    <div class="stat-card warm">
      <div class="label">Warm Tier</div>
      <div class="val">{stats.get('warm', 0)}</div>
    </div>
    <div class="stat-card cold">
      <div class="label">Cold Tier</div>
      <div class="val">{stats.get('cold', 0)}</div>
    </div>
    <div class="stat-card review" style="border-color: var(--clay); background: #FFF5F0;">
      <div class="label" style="color: var(--clay-d);">Needs Rewarm</div>
      <div class="val">{stats.get('review', 0)}</div>
    </div>
  </div>

  <div class="sec-head">
    <h2>🔥 Knowledge Review (Action Required)</h2>
  </div>
  <div class="grid">
"""
    
    if not needs_review:
        html += """<div style="grid-column: 1/-1; padding: 40px; text-align: center; color: var(--g500); border: 1.5px dashed var(--g300); border-radius: 14px;">All knowledge is up to date!</div>"""
    else:
        for tag, files in needs_review.items():
            safe_tag = html_lib.escape(tag)
            html += f"""
    <div class="card">
      <div><span class="card-tag">#{safe_tag}</span></div>
      <div style="font-family: var(--serif); font-size: 20px; font-weight: 500; margin-bottom: 12px;">{len(files)} files need review</div>
      <div class="scroll-list" style="max-height: 180px;">
"""
            files.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
            for f in files:
                safe_path = html_lib.escape(f['path'].replace('raw/', ''))
                safe_date = html_lib.escape(f.get('last_updated', ''))
                html += f"""<div class="file-item"><div class="top"><a href="#" data-path="raw/{safe_path}" class="path md-link">{safe_path}</a><span class="date">{safe_date}</span></div></div>"""
            html += """
      </div>
    </div>
"""

    html += f"""
  </div>

  <div class="sec-head" style="margin-top: 60px;">
    <h2>🗂️ Context Inventory</h2>
  </div>
  
  <div class="chart-container">
    <div class="chart-bar">
      {chart_bars}
    </div>
  </div>

  <div class="toolbar">
    <input type="text" id="searchInput" class="search-box" placeholder="Search files or tags...">
    <div class="filters">
      <button class="filter-btn active hot" data-tier="hot">Hot</button>
      <button class="filter-btn active warm" data-tier="warm">Warm</button>
      <button class="filter-btn active cold" data-tier="cold">Cold</button>
    </div>
  </div>
  
  <div class="accordion-group" id="inventoryGroup">
"""
    
    if not sorted_inventory:
        html += """<div style="padding: 40px; text-align: center; color: var(--g500); border: 1.5px dashed var(--g300); border-radius: 14px;">No context inventory found.</div>"""
    else:
        path_to_tier = {}
        for tier in ["hot", "warm", "cold"]:
            for f in state.get("tiers", {}).get(tier, []):
                path_to_tier[f["path"]] = tier
                
        for tag, data in sorted_inventory:
            files = data.get("files", [])
            files.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
            
            safe_tag = html_lib.escape(tag)
            alert_style = "border-color: var(--hot-color); background: #FFF0F0;" if tag == "untagged" else ""
            alert_tag = "⚠️ Uncategorized" if tag == "untagged" else f"#{safe_tag}"
            t_color = tag_colors[tag]
            
            html += f"""
    <details class="tag-accordion" data-tag="{safe_tag}" style="{alert_style}">
      <summary class="tag-summary">
        <div class="tag-title-wrap">
          <div class="tag-color-dot" style="background-color: {t_color};"></div>
          <span class="tag-name">{alert_tag}</span>
        </div>
        <div class="tag-stats-pill">
          <span>{data['total']} Total</span>
          <span class="h">{data['hot']} Hot</span>
          <span class="w">{data['warm']} Warm</span>
          <span class="c">{data['cold']} Cold</span>
          <span class="visible-count" style="display:none; color:var(--slate); font-weight:bold; border-left: 1px solid var(--g300); padding-left: 12px;"></span>
        </div>
      </summary>
      <div class="details-content">
        <div class="empty-msg">No files match the current filters.</div>
        <div class="scroll-list">
"""
            for f in files:
                f_tier = path_to_tier.get(f['path'], 'warm')
                safe_f_tier = html_lib.escape(f_tier)
                safe_path = html_lib.escape(f['path'].replace('raw/', ''))
                safe_date = html_lib.escape(f.get('last_updated', ''))
                html += f"""
          <div class="file-item inv-file" data-tier="{safe_f_tier}" data-name="{safe_path}">
            <div class="top">
              <div><span class="tier-badge"></span><a href="#" data-path="raw/{safe_path}" class="path md-link">{safe_path}</a></div>
              <span class="date">{safe_date}</span>
            </div>
          </div>
"""
            html += """
        </div>
      </div>
    </details>
"""

    html += """
  </div>
</div>

<script>
  // Injected File Contents
  const fileContents = {};
  let logoBase64 = "logo.png";
"""

    import base64
    logo_path = wiki_path / "logo.png"
    if logo_path.exists():
        with open(logo_path, "rb") as img_file:
            logo_b64_str = "data:image/png;base64," + base64.b64encode(img_file.read()).decode('utf-8')
            html += f"\n  logoBase64 = '{logo_b64_str}';\n"
            html += "  document.getElementById('favicon').href = logoBase64;\n"
            html += "  document.getElementById('mainLogo').src = logoBase64;\n"

    # Populate fileContents by reading all raw files from memory state
    html += "\n"
    for tier in ["hot", "warm", "cold"]:
        for f in state.get("tiers", {}).get(tier, []):
            f_path = f.get('path', '')
            actual_path = wiki_path / f_path
            if actual_path.exists() and actual_path.is_file():
                try:
                    with open(actual_path, 'r', encoding='utf-8') as rf:
                        content = rf.read()
                        html += f"  fileContents[{json.dumps(f_path)}] = {json.dumps(content)};\n"
                except:
                    pass

    html += """
  // Dashboard Logic
  const searchInput = document.getElementById('searchInput');
  const filterBtns = document.querySelectorAll('.filter-btn');
  const tagAccordions = document.querySelectorAll('.tag-accordion');
  
  let activeTiers = new Set(['hot', 'warm', 'cold']);
  
  function render() {
    const query = searchInput.value.toLowerCase();
    
    tagAccordions.forEach(acc => {
      const tag = acc.getAttribute('data-tag').toLowerCase();
      const files = acc.querySelectorAll('.inv-file');
      const emptyMsg = acc.querySelector('.empty-msg');
      const visCount = acc.querySelector('.visible-count');
      const pillSpans = acc.querySelectorAll('.tag-stats-pill span:not(.visible-count)');
      
      let visibleFiles = 0;
      
      files.forEach(file => {
        const tier = file.getAttribute('data-tier');
        const name = file.getAttribute('data-name').toLowerCase();
        
        const matchesTier = activeTiers.has(tier);
        const matchesSearch = name.includes(query);
        
        if (matchesTier && matchesSearch) {
          file.style.display = 'flex';
          visibleFiles++;
        } else {
          file.style.display = 'none';
        }
      });
      
      // If tag matches search exactly, we might want to show it even if files don't match, 
      // but usually users want to see files.
      const tagMatches = tag.includes(query);
      
      if (visibleFiles > 0) {
        emptyMsg.style.display = 'none';
      } else {
        emptyMsg.style.display = 'block';
      }
      
      // If there's an active filter or search, show the visible count override
      if (activeTiers.size < 3 || query.length > 0) {
        pillSpans.forEach(s => s.style.display = 'none');
        visCount.style.display = 'inline';
        visCount.textContent = `${visibleFiles} Visible`;
      } else {
        pillSpans.forEach(s => s.style.display = 'inline');
        visCount.style.display = 'none';
      }
      
      // Only hide the accordion entirely if it doesn't match the search query AND has no visible files
      if (visibleFiles === 0 && !tagMatches && query.length > 0) {
        acc.style.display = 'none';
      } else {
        acc.style.display = 'block';
      }
    });
  }
  
  searchInput.addEventListener('input', render);
  
  filterBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      const tier = e.target.getAttribute('data-tier');
      if (activeTiers.has(tier)) {
        activeTiers.delete(tier);
        e.target.classList.remove('active');
      } else {
        activeTiers.add(tier);
        e.target.classList.add('active');
      }
      render();
    });
  });
  
  // Tab Viewer Logic
  document.querySelectorAll('.md-link').forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const path = e.target.getAttribute('data-path');
      let content = fileContents[path];
      
      if (content) {
        let metaHtml = "";
        // Extract YAML Frontmatter
        const yamlMatch = content.match(/^---\\n([\\s\\S]*?)\\n---/);
        if (yamlMatch) {
            const yamlText = yamlMatch[1];
            content = content.replace(/^---\\n[\\s\\S]*?\\n---\\n*/, '');
            
            const lines = yamlText.split('\\n');
            let pillsHtml = "";
            let tagsHtml = "";
            let currentKey = "";
            let currentValues = [];

            const flushPill = () => {
                if (currentKey) {
                    if (currentKey.toLowerCase() === 'tags') {
                        currentValues.forEach(tag => {
                            const cleanTag = tag.replace(/['"]/g, '').trim();
                            if (cleanTag) {
                                tagsHtml += `<span class="tag-badge">#${cleanTag}</span>`;
                            }
                        });
                    } else {
                        const valStr = currentValues.join(', ').replace(/['"]/g, '').trim();
                        if (valStr) {
                            pillsHtml += `<div class="meta-pill"><span class="meta-key">${currentKey}</span><span class="meta-val">${valStr}</span></div>`;
                        }
                    }
                }
                currentKey = "";
                currentValues = [];
            };

            lines.forEach(line => {
                if (!line.trim()) return;
                
                if (line.trim().startsWith('-')) {
                    const val = line.trim().substring(1).trim();
                    if (val) currentValues.push(val);
                } else if (line.includes(':')) {
                    flushPill();
                    const parts = line.split(':');
                    currentKey = parts[0].trim();
                    const val = parts.slice(1).join(':').trim();
                    if (val) currentValues.push(val);
                }
            });
            flushPill();

            metaHtml = `
            <div class="meta-card">
              <div class="meta-header">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path><polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline><line x1="12" y1="22.08" x2="12" y2="12"></line></svg>
                Document Metadata
              </div>
              ${tagsHtml ? `<div class="tags-container">${tagsHtml}</div>` : ''}
              <div class="meta-grid">
                ${pillsHtml}
              </div>
            </div>`;
        }

        const parsed = marked.parse(content);
        const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>${path}</title>
  <link rel="icon" type="image/png" href="${logoBase64}">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown.min.css">
  <style>
    body { background: #0d1117; margin: 0; padding: 40px; font-family: system-ui, -apple-system, sans-serif; }
    .markdown-body { box-sizing: border-box; min-width: 200px; max-width: 900px; margin: 0 auto; padding: 45px; border-radius: 12px; background: #161b22; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
    .header-bar { max-width: 900px; margin: 0 auto 20px; display: flex; align-items: center; gap: 16px; }
    .header-bar img { width: 32px; height: 32px; border-radius: 8px; }
    .header-bar span { color: #8b949e; font-family: ui-monospace, monospace; font-size: 14px; }
    
    .meta-card { background: linear-gradient(145deg, #1e2228, #161b22); border: 1px solid #30363d; border-radius: 12px; padding: 20px; margin-bottom: 30px; box-shadow: 0 4px 12px rgba(0,0,0,0.2); }
    .meta-header { display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; color: #e6edf3; margin-bottom: 16px; text-transform: uppercase; letter-spacing: 0.05em; border-bottom: 1px solid #30363d; padding-bottom: 12px; }
    .meta-header svg { color: #58a6ff; }
    .tags-container { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px dashed #30363d; }
    .tag-badge { background: #1f6feb20; color: #58a6ff; border: 1px solid #1f6feb60; padding: 4px 12px; border-radius: 99px; font-size: 12px; font-weight: 600; font-family: ui-monospace, monospace; letter-spacing: 0.5px; }
    .meta-grid { display: flex; flex-wrap: wrap; gap: 12px; }
    .meta-pill { display: flex; align-items: stretch; background: #0d1117; border: 1px solid #30363d; border-radius: 6px; overflow: hidden; font-family: ui-monospace, monospace; font-size: 12px; }
    .meta-key { background: #21262d; color: #8b949e; padding: 6px 10px; font-weight: 600; border-right: 1px solid #30363d; }
    .meta-val { color: #c9d1d9; padding: 6px 12px; }
    
    @media (max-width: 767px) { .markdown-body { padding: 20px; } body { padding: 15px; } .meta-grid { flex-direction: column; } .meta-pill { width: 100%; } }
  </style>
</head>
<body data-color-mode="dark" data-dark-theme="dark">
  <div class="header-bar">
    <img src="${logoBase64}" alt="Logo">
    <span>${path}</span>
  </div>
  <article class="markdown-body">
    ${metaHtml}
    ${parsed}
  </article>
</body>
</html>`;
        const blob = new Blob([html], { type: 'text/html' });
        const url = URL.createObjectURL(blob);
        window.open(url, '_blank');
      } else {
        alert('File content not found.');
      }
    });
  });
</script>

</body>
</html>
"""

    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"HTML Dashboard generated at {out_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate static HTML Dashboard from JSON state.")
    parser.add_argument("--dir", required=True, help="Base wiki directory")
    args = parser.parse_args()
    
    wiki_path = Path(args.dir).resolve()
    state_file = wiki_path / "memory_state.json"
    out_file = wiki_path / "dashboard.html"
    
    generate_html(state_file, out_file)
