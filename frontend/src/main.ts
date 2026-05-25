// ==================== Main Game Entry ====================

import './style.css';
import { FarmWorld } from './engine/world/farmWorld';
import { GameRenderer } from './engine/renderer/gameRenderer';
import { InputHandler } from './engine/renderer/inputHandler';
import { GameUI } from './engine/ui/gameUI';
import { createCamera, updateCamera } from './engine/renderer/camera';
import { getCrop } from './engine/world/crops';
import { gridToScreen } from './engine/renderer/isoMath';
import { GridCell, GrowthStage } from './types';

class Game {
  private world: FarmWorld;
  private camera: ReturnType<typeof createCamera>;
  private renderer: GameRenderer;
  private input: InputHandler;
  private ui: GameUI;
  private lastTime = 0;
  private animTime = 0;

  constructor() {
    const canvas = document.getElementById('game-canvas') as HTMLCanvasElement;
    this.world = new FarmWorld(12, 12);
    this.camera = createCamera(0, 0, 1);
    this.renderer = new GameRenderer(canvas);
    this.ui = new GameUI();

    this.input = new InputHandler(canvas, this.camera, this.world, this.ui);

    // Wire up interactions
    this.input.onPlotClick = (cell, plot) => this.handlePlotClick(cell, plot);
    this.ui.onBuySeed = (cropId) => {
      this.ui.selectedCrop = cropId;
      this.ui.selectedTool = 'plant';
      this.ui.onToolChange?.('plant');
      this.ui.render();
    };
    this.ui.onSellItem = () => {};

    // Show tooltip on hover
    this.startTooltipUpdater();

    // Start game loop
    requestAnimationFrame((t) => this.loop(t));
  }

  private handlePlotClick(cell: GridCell, plot: import('./types').FarmPlot): void {
    const tool = this.ui.selectedTool;

    switch (tool) {
      case 'hoe':
        if (this.world.hoe(cell)) {
          this.showFloatingText(cell, '开垦!');
        }
        break;

      case 'water':
        if (this.world.water(cell)) {
          this.showFloatingText(cell, '浇水!');
        }
        break;

      case 'plant': {
        const cropId = this.ui.selectedCrop;
        if (this.world.plant(cell, cropId)) {
          this.showFloatingText(cell, '种植!');
        } else if (plot.cropType) {
          this.showFloatingText(cell, '已有作物');
        } else if (plot.tileType === 0) {
          this.showFloatingText(cell, '请先开垦');
        } else {
          this.showFloatingText(cell, '已种植');
        }
        break;
      }

      case 'harvest': {
        const result = this.world.harvest(cell);
        if (result) {
          const crop = getCrop(result.cropId);
          this.ui.money += crop?.sellPrice || 0;
          this.ui.addItem(result.cropId, result.name);
          this.ui.render();
          this.showFloatingText(cell, `+${crop?.sellPrice || 0}🪙`);
        } else if (plot.growthStage !== GrowthStage.Mature) {
          this.showFloatingText(cell, '未成熟');
        }
        break;
      }
    }
  }

  private floatingTexts: { cell: GridCell; text: string; alpha: number; y: number }[] = [];

  private showFloatingText(cell: GridCell, text: string): void {
    this.floatingTexts.push({ cell, text, alpha: 1, y: 0 });
  }

  private startTooltipUpdater(): void {
    const tooltip = document.getElementById('tooltip')!;
    const interval = setInterval(() => {
      const plot = this.input.hoveredPlot;
      if (plot) {
        const cropInfo = plot.cropType ? getCrop(plot.cropType) : null;
        const stageNames = ['空地', '种子', '发芽', '生长中', '已成熟✨'];
        tooltip.style.display = 'block';
        tooltip.innerHTML = `
          <div>坐标: (${plot.col}, ${plot.row})</div>
          <div>地块: ${plot.tileType === 0 ? '草地' : plot.tileType === 1 ? '耕地' : '已浇水'}</div>
          ${cropInfo ? `<div>作物: ${cropInfo.name} (${stageNames[plot.growthStage]})</div>` : ''}
          ${plot.health < 100 ? `<div>健康: ${plot.health}%</div>` : ''}
        `;
        tooltip.style.left = `${(this.input as any).lastMouse?.x + 15 || 0}px`;
        tooltip.style.top = `${(this.input as any).lastMouse?.y - 10 || 0}px`;
      } else {
        tooltip.style.display = 'none';
      }
    }, 100);
  }

  private loop(time: number): void {
    const dt = Math.min((time - this.lastTime) / 1000, 0.1);
    this.lastTime = time;
    this.animTime = time;

    // Update
    updateCamera(this.camera, dt);
    this.world.update(dt);

    // Render
    this.renderer.render(this.world, this.camera, this.input.hoveredPlot, this.animTime);

    // Render floating texts
    this.renderFloatingTexts();

    requestAnimationFrame((t) => this.loop(t));
  }

  private renderFloatingTexts(): void {
    const ctx = (this.renderer as any).ctx;
    const cam = this.camera;
    this.floatingTexts = this.floatingTexts.filter(ft => {
      ft.alpha -= 0.015;
      ft.y -= 0.5;
      if (ft.alpha <= 0) return false;

      const { x, y } = gridToScreen(ft.cell.col, ft.cell.row);
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalAlpha = ft.alpha;
      ctx.fillStyle = '#fff';
      ctx.strokeStyle = '#333';
      ctx.lineWidth = 3;
      ctx.font = 'bold 16px sans-serif';
      ctx.textAlign = 'center';
      const sx = x * cam.zoom + this.renderer.canvas.width / 2 - cam.x * cam.zoom;
      const sy = y * cam.zoom + this.renderer.canvas.height / 2 - cam.y * cam.zoom + ft.y;
      ctx.strokeText(ft.text, sx, sy);
      ctx.fillText(ft.text, sx, sy);
      ctx.restore();
      return true;
    });
  }
}

// Start
window.addEventListener('DOMContentLoaded', () => {
  new Game();
});
