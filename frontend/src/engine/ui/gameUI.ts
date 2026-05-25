// ==================== UI System ====================

import { UIPanel, InventoryItem, PlayerInfo } from '../../types';
import { getCropList, getCropsByLevel, getCrop, CROPS } from '../world/crops';

export class GameUI {
  private container: HTMLDivElement;

  // State
  money: number = 1000;
  inventory: InventoryItem[] = [];
  activePanel: UIPanel = UIPanel.None;
  selectedTool: string = 'water'; // hoe, water, harvest, plant, weed, pesticide
  selectedCrop: string = 'cabbage';
  playerLevel: number = 1;
  playerExp: number = 0;
  playerExpToNext: number = 100;
  diamonds: number = 0;

  // Shop filters
  shopFilter: string = 'all'; // all, 蔬菜, 水果, 谷物, 坚果, 花卉, 特产, 仙果

  // Callbacks
  onBuySeed?: (cropId: string) => void;
  onToolChange?: (tool: string) => void;
  onCropSelect?: (cropId: string) => void;
  onSellItem?: (cropId: string, qty: number) => void;

  constructor() {
    this.container = document.getElementById('ui-overlay') as HTMLDivElement;
    this.render();
  }

  updatePlayer(info: Partial<PlayerInfo>): void {
    if (info.coins !== undefined) this.money = info.coins;
    if (info.level !== undefined) this.playerLevel = info.level;
    if (info.exp !== undefined) this.playerExp = info.exp;
    if (info.expToNext !== undefined) this.playerExpToNext = info.expToNext;
    if (info.diamonds !== undefined) this.diamonds = info.diamonds;
    this.render();
  }

  showPanel(panel: UIPanel): void {
    this.activePanel = this.activePanel === panel ? UIPanel.None : panel;
    this.render();
  }

  addItem(cropId: string, name: string, qty: number = 1): void {
    const existing = this.inventory.find(i => i.cropId === cropId);
    if (existing) {
      existing.quantity += qty;
    } else {
      this.inventory.push({ cropId, name, quantity: qty });
    }
    this.render();
  }

  removeItem(cropId: string, qty: number = 1): boolean {
    const idx = this.inventory.findIndex(i => i.cropId === cropId);
    if (idx === -1) return false;
    if (this.inventory[idx].quantity > qty) {
      this.inventory[idx].quantity -= qty;
    } else {
      this.inventory.splice(idx, 1);
    }
    this.render();
    return true;
  }

  render(): void {
    this.container.innerHTML = '';

    // Top info bar
    const topBar = document.createElement('div');
    topBar.className = 'top-bar';
    const expPct = this.playerExpToNext > 0
      ? Math.min(100, (this.playerExp / this.playerExpToNext) * 100)
      : 0;
    topBar.innerHTML = `
      <div class="player-info">
        <span class="level-badge">⭐ Lv.${this.playerLevel}</span>
        <div class="exp-bar-wrap">
          <div class="exp-bar" style="width:${expPct}%"></div>
          <span class="exp-text">${this.playerExp}/${this.playerExpToNext}</span>
        </div>
      </div>
      <div class="game-title">🌾 快乐农场</div>
      <div class="money-display">
        <span>🪙 ${this.money.toLocaleString()}</span>
        <span>💎 ${this.diamonds}</span>
      </div>
    `;
    this.container.appendChild(topBar);

    // Toolbar at bottom
    const toolbar = document.createElement('div');
    toolbar.className = 'toolbar';
    const tools = [
      { id: 'water', icon: '💧', name: '浇水' },
      { id: 'weed', icon: '🌿', name: '除草' },
      { id: 'pesticide', icon: '🐛', name: '杀虫' },
      { id: 'harvest', icon: '🌾', name: '收获' },
      { id: 'plant', icon: '🌱', name: '种植' },
    ];
    tools.forEach(t => {
      const btn = document.createElement('button');
      btn.className = `tool-btn ${this.selectedTool === t.id ? 'active' : ''}`;
      btn.innerHTML = `<span class="tool-icon">${t.icon}</span><span class="tool-name">${t.name}</span>`;
      btn.onclick = () => {
        this.selectedTool = t.id;
        this.onToolChange?.(t.id);
        this.render();
      };
      toolbar.appendChild(btn);
    });
    this.container.appendChild(toolbar);

    // Side panel buttons
    const sideButtons = document.createElement('div');
    sideButtons.className = 'side-buttons';

    const panels = [
      { panel: UIPanel.Shop, icon: '🏪', name: '商店' },
      { panel: UIPanel.Inventory, icon: '📦', name: '仓库' },
      { panel: UIPanel.Friends, icon: '👥', name: '好友' },
    ];
    panels.forEach(p => {
      const btn = document.createElement('button');
      btn.className = `panel-btn ${this.activePanel === p.panel ? 'active' : ''}`;
      btn.textContent = `${p.icon} ${p.name}`;
      btn.onclick = () => this.showPanel(p.panel);
      sideButtons.appendChild(btn);
    });

    this.container.appendChild(sideButtons);

    // Active panel content
    if (this.activePanel === UIPanel.Shop) {
      this.renderShopPanel();
    } else if (this.activePanel === UIPanel.Inventory) {
      this.renderInventoryPanel();
    } else if (this.activePanel === UIPanel.Friends) {
      this.renderFriendsPanel();
    }
  }

  private renderShopPanel(): void {
    const panel = document.createElement('div');
    panel.className = 'panel shop-panel';

    panel.innerHTML = `
      <div class="panel-header">
        <h3>🌾 种子商店</h3>
        <button class="close-btn" id="close-shop">✕</button>
      </div>
      <div class="shop-filters">
        <button class="filter-btn ${this.shopFilter === 'all' ? 'active' : ''}" data-filter="all">全部</button>
        <button class="filter-btn ${this.shopFilter === '蔬菜' ? 'active' : ''}" data-filter="蔬菜">🥬蔬菜</button>
        <button class="filter-btn ${this.shopFilter === '水果' ? 'active' : ''}" data-filter="水果">🍎水果</button>
        <button class="filter-btn ${this.shopFilter === '谷物' ? 'active' : ''}" data-filter="谷物">🌽谷物</button>
        <button class="filter-btn ${this.shopFilter === '花卉' ? 'active' : ''}" data-filter="花卉">🌻花卉</button>
        <button class="filter-btn ${this.shopFilter === '特产' ? 'active' : ''}" data-filter="特产">🍄特产</button>
        <button class="filter-btn ${this.shopFilter === '仙果' ? 'active' : ''}" data-filter="仙果">🍑仙果</button>
      </div>
      <div class="shop-list" id="shop-list"></div>
    `;

    // Wire close
    panel.querySelector('#close-shop')!.addEventListener('click', () => this.showPanel(UIPanel.Shop));

    // Wire filters
    panel.querySelectorAll('.filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        this.shopFilter = (btn as HTMLElement).dataset.filter || 'all';
        this.render();
      });
    });

    // Populate items
    const list = panel.querySelector('#shop-list')!;
    let crops = getCropsByLevel(this.playerLevel);
    if (this.shopFilter !== 'all') {
      crops = crops.filter(c => (c as any).category === this.shopFilter);
    }

    crops.forEach(crop => {
      const growMin = Math.floor(crop.growTime / 60000);
      const c = crop as any;
      const item = document.createElement('div');
      item.className = 'shop-item';
      item.innerHTML = `
        <div class="crop-info">
          <span class="crop-dot" style="background:${crop.color}"></span>
          <div class="crop-detail">
            <span class="crop-name">${crop.name} <small class="crop-lv">Lv.${c.unlockLevel || 1}</small></small>
            <span class="crop-meta">💰${crop.seedPrice} → 🪙${crop.sellPrice} | ⏱${growMin}分 | 📦${c.baseYield || 1}个</span>
          </div>
        </div>
        <button class="buy-btn" ${this.money < crop.seedPrice ? 'disabled' : ''}>
          购买种子
        </button>
      `;
      const buyBtn = item.querySelector('.buy-btn') as HTMLButtonElement;
      buyBtn.onclick = () => {
        if (this.money >= crop.seedPrice) {
          this.money -= crop.seedPrice;
          this.onBuySeed?.(crop.id);
        }
      };
      list.appendChild(item);
    });

    this.container.appendChild(panel);
  }

  private renderInventoryPanel(): void {
    const panel = document.createElement('div');
    panel.className = 'panel inventory-panel';

    panel.innerHTML = `
      <div class="panel-header">
        <h3>📦 仓库</h3>
        <button class="close-btn" id="close-inv">✕</button>
      </div>
      <div class="inventory-list" id="inv-list"></div>
    `;

    panel.querySelector('#close-inv')!.addEventListener('click', () => this.showPanel(UIPanel.Inventory));

    const list = panel.querySelector('#inv-list')!;

    if (this.inventory.length === 0) {
      list.innerHTML = '<div class="empty-msg">仓库是空的</div>';
    } else {
      this.inventory.forEach(item => {
        const crop = CROPS[item.cropId];
        const el = document.createElement('div');
        el.className = 'inventory-item';
        el.innerHTML = `
          <div class="crop-info">
            <span class="crop-dot" style="background:${crop?.color || '#888'}"></span>
            <span class="crop-name">${item.name}</span>
            <span class="crop-qty">×${item.quantity}</span>
          </div>
          <div class="sell-actions">
            <button class="sell-btn" data-sell="1">出售1个 🪙${crop?.sellPrice || 0}</button>
            <button class="sell-btn sell-all" data-sell="${item.quantity}">全部出售 🪙${((crop?.sellPrice || 0) * item.quantity).toLocaleString()}</button>
          </div>
        `;
        el.querySelectorAll('.sell-btn').forEach(btn => {
          btn.addEventListener('click', () => {
            const qty = parseInt((btn as HTMLElement).dataset.sell || '1');
            if (this.removeItem(item.cropId, qty)) {
              this.money += (crop?.sellPrice || 0) * qty;
              this.onSellItem?.(item.cropId, qty);
            }
          });
        });
        list.appendChild(el);
      });
    }

    this.container.appendChild(panel);
  }

  private renderFriendsPanel(): void {
    const panel = document.createElement('div');
    panel.className = 'panel friends-panel';
    panel.innerHTML = `
      <div class="panel-header">
        <h3>👥 好友</h3>
        <button class="close-btn" id="close-fr">✕</button>
      </div>
      <div class="friends-list">
        <div class="empty-msg">暂无好友，快去添加吧！</div>
      </div>
    `;
    panel.querySelector('#close-fr')!.addEventListener('click', () => this.showPanel(UIPanel.Friends));
    this.container.appendChild(panel);
  }
}
