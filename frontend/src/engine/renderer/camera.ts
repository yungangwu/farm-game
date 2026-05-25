// ==================== Camera System ====================

import { Camera, Vec2 } from '../../types';

export function createCamera(x = 0, y = 0, zoom = 1): Camera {
  return { x, y, zoom, targetX: x, targetY: y };
}

/**
 * Smoothly interpolate camera towards target (lerp)
 */
export function updateCamera(cam: Camera, dt: number, speed = 5): void {
  const t = 1 - Math.exp(-speed * dt);
  cam.x += (cam.targetX - cam.x) * t;
  cam.y += (cam.targetY - cam.y) * t;
}

/**
 * Pan camera by delta (in world space)
 */
export function panCamera(cam: Camera, dx: number, dy: number): void {
  cam.targetX += dx / cam.zoom;
  cam.targetY += dy / cam.zoom;
}

/**
 * Zoom camera centered on screen point
 */
export function zoomCamera(cam: Camera, factor: number, screenPoint: Vec2): void {
  const oldZoom = cam.zoom;
  cam.zoom = Math.max(0.3, Math.min(3, cam.zoom * factor));
  const scale = cam.zoom / oldZoom;
  cam.targetX = screenPoint.x - (screenPoint.x - cam.targetX) * scale;
  cam.targetY = screenPoint.y - (screenPoint.y - cam.targetY) * scale;
}

/**
 * Apply camera transform to context
 */
export function applyCamera(ctx: CanvasRenderingContext2D, cam: Camera, canvasW: number, canvasH: number): void {
  ctx.setTransform(cam.zoom, 0, 0, cam.zoom, 0, 0);
  ctx.translate(canvasW / (2 * cam.zoom) - cam.x, canvasH / (2 * cam.zoom) - cam.y);
}

/**
 * Convert screen coords to world coords
 */
export function screenToWorld(sx: number, sy: number, cam: Camera, canvasW: number, canvasH: number): Vec2 {
  return {
    x: (sx - canvasW / 2) / cam.zoom + cam.x,
    y: (sy - canvasH / 2) / cam.zoom + cam.y,
  };
}
