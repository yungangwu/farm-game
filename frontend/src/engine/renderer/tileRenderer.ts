// ==================== Tile Renderer ====================

import { FarmPlot, TileType, GrowthStage } from '../../types';
import { drawIsoDiamond, TILE_W, TILE_H, gridToScreen } from '../renderer/isoMath';
import { getCrop } from '../world/crops';

const TILE_COLORS: Record<TileType, string> = {
  [TileType.Grass]: '#5d9e3c',
  [TileType.Soil]: '#8b6c42',
  [TileType.Watered]: '#6b4e2e',
};

const TILE_OUTLINE = '#3a5a25';

export function renderTile(ctx: CanvasRenderingContext2D, plot: FarmPlot): void {
  // Draw base tile
  const baseColor = TILE_COLORS[plot.tileType];
  drawIsoDiamond(ctx, plot.col, plot.row, baseColor, TILE_OUTLINE, 1);

  // Subtle grid pattern for grass
  if (plot.tileType === TileType.Grass) {
    const { x, y } = gridToScreen(plot.col, plot.row);
    ctx.fillStyle = '#6aad48';
    ctx.globalAlpha = 0.3;
    ctx.fillRect(x - 4, y - 2, 8, 4);
    ctx.globalAlpha = 1;
  }

  // Render crop if present
  if (plot.cropType && plot.growthStage !== GrowthStage.Empty) {
    renderCrop(ctx, plot);
  }
}

function renderCrop(ctx: CanvasRenderingContext2D, plot: FarmPlot): void {
  const crop = getCrop(plot.cropType!);
  if (!crop) return;

  const { x, y } = gridToScreen(plot.col, plot.row);

  switch (plot.growthStage) {
    case GrowthStage.Seed:
      // Small dot
      ctx.fillStyle = '#654321';
      ctx.beginPath();
      ctx.arc(x, y, 3, 0, Math.PI * 2);
      ctx.fill();
      break;

    case GrowthStage.Sprout:
      // Small green sprout
      ctx.strokeStyle = '#228b22';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(x, y + 2);
      ctx.lineTo(x, y - 6);
      ctx.stroke();
      // Two tiny leaves
      ctx.fillStyle = '#32cd32';
      ctx.beginPath();
      ctx.ellipse(x - 3, y - 4, 3, 2, -0.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(x + 3, y - 4, 3, 2, 0.5, 0, Math.PI * 2);
      ctx.fill();
      break;

    case GrowthStage.Growing:
      // Medium plant
      ctx.strokeStyle = '#228b22';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(x, y + 4);
      ctx.lineTo(x, y - 10);
      ctx.stroke();
      ctx.fillStyle = '#32cd32';
      ctx.beginPath();
      ctx.ellipse(x - 5, y - 6, 5, 3, -0.4, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(x + 5, y - 6, 5, 3, 0.4, 0, Math.PI * 2);
      ctx.fill();
      // Crop-colored bud
      ctx.fillStyle = crop.color;
      ctx.globalAlpha = 0.6;
      ctx.beginPath();
      ctx.arc(x, y - 10, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1;
      break;

    case GrowthStage.Mature:
      // Full grown crop with produce
      ctx.strokeStyle = '#1a6b1a';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(x, y + 4);
      ctx.lineTo(x, y - 14);
      ctx.stroke();
      ctx.fillStyle = '#228b22';
      ctx.beginPath();
      ctx.ellipse(x - 6, y - 6, 6, 4, -0.3, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(x + 6, y - 6, 6, 4, 0.3, 0, Math.PI * 2);
      ctx.fill();
      // Ripe produce
      ctx.fillStyle = crop.color;
      ctx.beginPath();
      ctx.arc(x, y - 14, 7, 0, Math.PI * 2);
      ctx.fill();
      // Highlight
      ctx.fillStyle = 'rgba(255,255,255,0.3)';
      ctx.beginPath();
      ctx.arc(x - 2, y - 16, 3, 0, Math.PI * 2);
      ctx.fill();
      // Sparkle effect for mature
      ctx.strokeStyle = '#ffd700';
      ctx.lineWidth = 1;
      drawSparkle(ctx, x + 8, y - 14, 4);
      drawSparkle(ctx, x - 8, y - 10, 3);
      break;
  }
}

function drawSparkle(ctx: CanvasRenderingContext2D, x: number, y: number, size: number): void {
  ctx.beginPath();
  ctx.moveTo(x, y - size);
  ctx.lineTo(x, y + size);
  ctx.moveTo(x - size, y);
  ctx.lineTo(x + size, y);
  ctx.stroke();
}
