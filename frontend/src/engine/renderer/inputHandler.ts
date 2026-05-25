// ==================== Input Handler ====================

import { Camera, FarmPlot, GridCell } from '../../types';
import { FarmWorld } from '../world/farmWorld';
import { GameUI } from '../ui/gameUI';
import { screenToWorld, panCamera, zoomCamera } from './camera';
import { screenToGrid, isPointInTile } from './isoMath';

type PlotCallback = (cell: GridCell, plot: FarmPlot) => void;

export class InputHandler {
  private canvas: HTMLCanvasElement;
  private camera: Camera;
  private world: FarmWorld;
  private ui: GameUI;

  // Drag state
  private isDragging = false;
  private dragStart = { x: 0, y: 0 };
  private lastMouse = { x: 0, y: 0 };

  // Hover state
  hoveredPlot: FarmPlot | null = null;

  // Plot interaction callback
  onPlotClick?: PlotCallback;

  constructor(canvas: HTMLCanvasElement, camera: Camera, world: FarmWorld, ui: GameUI) {
    this.canvas = canvas;
    this.camera = camera;
    this.world = world;
    this.ui = ui;

    canvas.addEventListener('mousedown', (e) => this.onMouseDown(e));
    canvas.addEventListener('mousemove', (e) => this.onMouseMove(e));
    canvas.addEventListener('mouseup', (e) => this.onMouseUp(e));
    canvas.addEventListener('wheel', (e) => this.onWheel(e), { passive: false });
    canvas.addEventListener('contextmenu', (e) => e.preventDefault());

    // Touch support
    canvas.addEventListener('touchstart', (e) => this.onTouchStart(e), { passive: false });
    canvas.addEventListener('touchmove', (e) => this.onTouchMove(e), { passive: false });
    canvas.addEventListener('touchend', (e) => this.onTouchEnd(e));
  }

  private getCanvasPos(e: MouseEvent): { x: number; y: number } {
    const rect = this.canvas.getBoundingClientRect();
    return { x: e.clientX - rect.left, y: e.clientY - rect.top };
  }

  private onMouseDown(e: MouseEvent): void {
    const pos = this.getCanvasPos(e);
    if (e.button === 1 || e.button === 2 || (e.button === 0 && e.shiftKey)) {
      // Middle click, right click, or shift+left = pan
      this.isDragging = true;
      this.dragStart = pos;
      this.lastMouse = pos;
      this.canvas.style.cursor = 'grabbing';
    } else if (e.button === 0) {
      this.dragStart = pos;
      this.lastMouse = pos;
      this.isDragging = false;
    }
  }

  private onMouseMove(e: MouseEvent): void {
    const pos = this.getCanvasPos(e);

    if (this.isDragging) {
      const dx = pos.x - this.lastMouse.x;
      const dy = pos.y - this.lastMouse.y;
      panCamera(this.camera, -dx, -dy);
      this.lastMouse = pos;
    } else {
      // Update hover
      const world = screenToWorld(pos.x, pos.y, this.camera, this.canvas.width, this.canvas.height);
      const cell = screenToGrid(world.x, world.y);
      const plot = this.world.getPlot(cell.col, cell.row);
      this.hoveredPlot = plot;
      this.canvas.style.cursor = plot ? 'pointer' : 'default';
    }
  }

  private onMouseUp(e: MouseEvent): void {
    if (this.isDragging) {
      this.isDragging = false;
      this.canvas.style.cursor = 'default';
      return;
    }

    // Check if it was a click (not a drag)
    const pos = this.getCanvasPos(e);
    const dist = Math.hypot(pos.x - this.dragStart.x, pos.y - this.dragStart.y);
    if (dist > 5) return; // was a drag

    // Convert to world coordinates
    const world = screenToWorld(pos.x, pos.y, this.camera, this.canvas.width, this.canvas.height);
    const cell = screenToGrid(world.x, world.y);
    const plot = this.world.getPlot(cell.col, cell.row);

    if (plot) {
      this.onPlotClick?.(cell, plot);
    }
  }

  private onWheel(e: WheelEvent): void {
    e.preventDefault();
    const pos = this.getCanvasPos(e);
    const factor = e.deltaY < 0 ? 1.1 : 0.9;
    zoomCamera(this.camera, factor, pos);
  }

  // Touch support
  private lastTouches: { x: number; y: number }[] = [];

  private onTouchStart(e: TouchEvent): void {
    e.preventDefault();
    this.lastTouches = Array.from(e.touches).map(t => ({
      x: t.clientX - this.canvas.getBoundingClientRect().left,
      y: t.clientY - this.canvas.getBoundingClientRect().top,
    }));
  }

  private onTouchMove(e: TouchEvent): void {
    e.preventDefault();
    const touches = Array.from(e.touches).map(t => ({
      x: t.clientX - this.canvas.getBoundingClientRect().left,
      y: t.clientY - this.canvas.getBoundingClientRect().top,
    }));

    if (touches.length === 1 && this.lastTouches.length === 1) {
      const dx = touches[0].x - this.lastTouches[0].x;
      const dy = touches[0].y - this.lastTouches[0].y;
      panCamera(this.camera, -dx, -dy);
    } else if (touches.length === 2 && this.lastTouches.length === 2) {
      // Pinch zoom
      const oldDist = Math.hypot(
        this.lastTouches[0].x - this.lastTouches[1].x,
        this.lastTouches[0].y - this.lastTouches[1].y,
      );
      const newDist = Math.hypot(
        touches[0].x - touches[1].x,
        touches[0].y - touches[1].y,
      );
      if (oldDist > 0) {
        const factor = newDist / oldDist;
        const cx = (touches[0].x + touches[1].x) / 2;
        const cy = (touches[0].y + touches[1].y) / 2;
        zoomCamera(this.camera, factor, { x: cx, y: cy });
      }
    }

    this.lastTouches = touches;
  }

  private onTouchEnd(e: TouchEvent): void {
    if (e.changedTouches.length === 1 && this.lastTouches.length === 1) {
      // Tap
      const touch = e.changedTouches[0];
      const pos = {
        x: touch.clientX - this.canvas.getBoundingClientRect().left,
        y: touch.clientY - this.canvas.getBoundingClientRect().top,
      };
      const dist = Math.hypot(pos.x - this.lastTouches[0].x, pos.y - this.lastTouches[0].y);
      if (dist < 10) {
        const world = screenToWorld(pos.x, pos.y, this.camera, this.canvas.width, this.canvas.height);
        const cell = screenToGrid(world.x, world.y);
        const plot = this.world.getPlot(cell.col, cell.row);
        if (plot) {
          this.onPlotClick?.(cell, plot);
        }
      }
    }
    this.lastTouches = Array.from(e.touches).map(t => ({
      x: t.clientX - this.canvas.getBoundingClientRect().left,
      y: t.clientY - this.canvas.getBoundingClientRect().top,
    }));
  }
}
