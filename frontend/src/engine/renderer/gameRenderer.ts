// ==================== Game Renderer (Main Rendering Pipeline) ====================

import { FarmWorld } from '../world/farmWorld';
import { Camera, FarmPlot } from '../../types';
import { applyCamera } from './camera';
import { renderTile } from './tileRenderer';
import { gridToScreen, TILE_W, TILE_H } from './isoMath';

export class GameRenderer {
  canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private lastTime = 0;

  constructor(canvas: HTMLCanvasElement) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d')!;
    this.resize();
    window.addEventListener('resize', () => this.resize());
  }

  resize(): void {
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  }

  render(world: FarmWorld, camera: Camera, hoveredPlot: FarmPlot | null, time: number): void {
    const { ctx, canvas } = this;
    const w = canvas.width;
    const h = canvas.height;

    // Clear
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#87ceeb'; // Sky blue background
    ctx.fillRect(0, 0, w, h);

    // Draw clouds (decorative)
    this.drawClouds(ctx, w, time);

    // Apply camera transform
    applyCamera(ctx, camera, w, h);

    // Render ground tiles (back to front for isometric)
    for (let r = 0; r < world.rows; r++) {
      for (let c = 0; c < world.cols; c++) {
        renderTile(ctx, world.plots[r][c]);
      }
    }

    // Highlight hovered tile
    if (hoveredPlot) {
      const { x, y } = gridToScreen(hoveredPlot.col, hoveredPlot.row);
      const hw = TILE_W / 2;
      const hh = TILE_H / 2;
      ctx.beginPath();
      ctx.moveTo(x, y - hh);
      ctx.lineTo(x + hw, y);
      ctx.lineTo(x, y + hh);
      ctx.lineTo(x - hw, y);
      ctx.closePath();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2.5;
      ctx.stroke();
      ctx.fillStyle = 'rgba(255, 255, 255, 0.15)';
      ctx.fill();
    }

    // Reset transform for HUD
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  private drawClouds(ctx: CanvasRenderingContext2D, w: number, time: number): void {
    ctx.fillStyle = 'rgba(255, 255, 255, 0.7)';
    const offset = (time * 0.01) % (w + 400);
    this.drawCloud(ctx, offset - 200, 60, 1.0);
    this.drawCloud(ctx, (offset + 400) % (w + 400) - 200, 100, 0.7);
    this.drawCloud(ctx, (offset + 800) % (w + 400) - 200, 40, 0.8);
  }

  private drawCloud(ctx: CanvasRenderingContext2D, x: number, y: number, scale: number): void {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(scale, scale);
    ctx.beginPath();
    ctx.arc(0, 0, 30, 0, Math.PI * 2);
    ctx.arc(35, -5, 25, 0, Math.PI * 2);
    ctx.arc(60, 0, 28, 0, Math.PI * 2);
    ctx.arc(20, 10, 20, 0, Math.PI * 2);
    ctx.arc(45, 10, 22, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
}
