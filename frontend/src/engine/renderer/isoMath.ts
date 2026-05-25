// ==================== Isometric Math Utilities ====================

import { Vec2, GridCell } from '../../types';

// Standard isometric tile dimensions
export const TILE_W = 64; // width of isometric diamond
export const TILE_H = 32; // height of isometric diamond

/**
 * Convert grid cell (col, row) to screen (pixel) coordinates
 * Origin at top-center of the diamond
 */
export function gridToScreen(col: number, row: number): Vec2 {
  return {
    x: (col - row) * (TILE_W / 2),
    y: (col + row) * (TILE_H / 2),
  };
}

/**
 * Convert screen (pixel) coordinates back to grid cell
 */
export function screenToGrid(sx: number, sy: number): GridCell {
  const col = Math.floor((sx / (TILE_W / 2) + sy / (TILE_H / 2)) / 2);
  const row = Math.floor((sy / (TILE_H / 2) - sx / (TILE_W / 2)) / 2);
  return { col, row };
}

/**
 * Draw an isometric diamond tile
 */
export function drawIsoDiamond(
  ctx: CanvasRenderingContext2D,
  col: number,
  row: number,
  fill: string,
  stroke?: string,
  lineWidth?: number,
): void {
  const { x, y } = gridToScreen(col, row);
  const hw = TILE_W / 2;
  const hh = TILE_H / 2;

  ctx.beginPath();
  ctx.moveTo(x, y - hh);       // top
  ctx.lineTo(x + hw, y);       // right
  ctx.lineTo(x, y + hh);       // bottom
  ctx.lineTo(x - hw, y);       // left
  ctx.closePath();

  ctx.fillStyle = fill;
  ctx.fill();

  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = lineWidth ?? 1;
    ctx.stroke();
  }
}

/**
 * Check if a screen point is inside an isometric tile diamond
 */
export function isPointInTile(sx: number, sy: number, col: number, row: number): boolean {
  const { x, y } = gridToScreen(col, row);
  const hw = TILE_W / 2;
  const hh = TILE_H / 2;

  // Transform to diamond-local coords
  const dx = Math.abs(sx - x);
  const dy = Math.abs(sy - y);

  // Inside the diamond: dx/hw + dy/hh <= 1
  return (dx / hw + dy / hh) <= 1;
}
