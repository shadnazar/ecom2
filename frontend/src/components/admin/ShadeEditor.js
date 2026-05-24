import React, { useState } from 'react';
import { Plus, Trash2, Palette } from 'lucide-react';

/**
 * ShadeEditor — Admin UI for managing cosmetics shade variants.
 *
 * Each shade: { id, name, hex, image, sku, stock_qty }
 *
 * - id is auto-slugged from name (lowercased, dashed) and kept stable on edit.
 * - Hex picker uses the native color input for simplicity.
 * - Stock per-shade replaces the parent product's stock_qty when shades exist.
 * - Image is optional (text URL field; reuses the same Cloudinary URLs the
 *   admin pastes elsewhere).
 *
 * Designed to be drop-in for both the "Create new product" panel and the
 * "Edit existing product" panel in AdminProducts.
 */
export default function ShadeEditor({ shades = [], onChange }) {
  const [draft, setDraft] = useState({ name: '', hex: '#c08070', stock_qty: 50, sku: '', image: '' });

  const slugify = (s) =>
    String(s || '')
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '')
      .slice(0, 40);

  const addShade = () => {
    const name = (draft.name || '').trim();
    if (!name) return;
    // Avoid duplicate IDs
    const baseId = slugify(name);
    let id = baseId;
    let n = 2;
    while (shades.some((s) => s.id === id)) id = `${baseId}-${n++}`;
    onChange([
      ...shades,
      {
        id,
        name,
        hex: draft.hex || '#cccccc',
        stock_qty: parseInt(draft.stock_qty || 0, 10),
        sku: draft.sku || '',
        image: draft.image || '',
      },
    ]);
    setDraft({ name: '', hex: '#c08070', stock_qty: 50, sku: '', image: '' });
  };

  const updateShade = (idx, patch) => {
    const next = shades.map((s, i) => (i === idx ? { ...s, ...patch } : s));
    onChange(next);
  };
  const removeShade = (idx) => onChange(shades.filter((_, i) => i !== idx));

  return (
    <div className="bg-rose-50/40 border border-rose-100 rounded-xl p-3" data-testid="shade-editor">
      <div className="flex items-center gap-2 mb-3">
        <Palette size={15} className="text-rose-600" />
        <p className="text-xs font-bold text-rose-700 uppercase tracking-wide">Shade Variants</p>
        <span className="text-[10px] text-stone-500">(cosmetics only — leave empty for single-SKU products)</span>
      </div>

      {shades.length > 0 && (
        <div className="space-y-2 mb-3">
          {shades.map((s, idx) => (
            <div key={s.id || idx} className="bg-white border border-stone-200 rounded-lg p-2.5 flex flex-wrap items-center gap-2" data-testid={`shade-row-${idx}`}>
              <div className="relative">
                <input
                  type="color"
                  value={s.hex || '#cccccc'}
                  onChange={(e) => updateShade(idx, { hex: e.target.value })}
                  className="w-9 h-9 rounded-full cursor-pointer border-2 border-white shadow"
                  title="Pick shade color"
                  aria-label={`Color for ${s.name}`}
                />
              </div>
              <input
                type="text"
                value={s.name || ''}
                onChange={(e) => updateShade(idx, { name: e.target.value })}
                placeholder="Shade name (e.g. Nude Rose)"
                className="flex-1 min-w-[140px] px-2.5 py-1.5 border border-stone-200 rounded-md text-xs"
                data-testid={`shade-name-${idx}`}
              />
              <input
                type="number"
                value={s.stock_qty ?? 0}
                onChange={(e) => updateShade(idx, { stock_qty: parseInt(e.target.value || '0', 10) })}
                placeholder="Stock"
                min="0"
                className="w-20 px-2.5 py-1.5 border border-stone-200 rounded-md text-xs"
                title="Stock quantity for this shade"
                data-testid={`shade-stock-${idx}`}
              />
              <input
                type="text"
                value={s.sku || ''}
                onChange={(e) => updateShade(idx, { sku: e.target.value })}
                placeholder="SKU (optional)"
                className="w-28 px-2.5 py-1.5 border border-stone-200 rounded-md text-xs"
              />
              <input
                type="text"
                value={s.image || ''}
                onChange={(e) => updateShade(idx, { image: e.target.value })}
                placeholder="Image URL (optional)"
                className="flex-1 min-w-[140px] px-2.5 py-1.5 border border-stone-200 rounded-md text-xs"
              />
              <button
                type="button"
                onClick={() => removeShade(idx)}
                className="text-rose-500 hover:bg-rose-50 p-1.5 rounded-md"
                title="Remove shade"
                data-testid={`shade-remove-${idx}`}
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Add new */}
      <div className="bg-white border border-dashed border-rose-300 rounded-lg p-2.5 flex flex-wrap items-center gap-2">
        <input
          type="color"
          value={draft.hex}
          onChange={(e) => setDraft({ ...draft, hex: e.target.value })}
          className="w-9 h-9 rounded-full cursor-pointer border-2 border-white shadow"
          title="Pick color"
        />
        <input
          type="text"
          value={draft.name}
          onChange={(e) => setDraft({ ...draft, name: e.target.value })}
          placeholder="Shade name (e.g. Nude Rose)"
          className="flex-1 min-w-[140px] px-2.5 py-1.5 border border-stone-200 rounded-md text-xs"
          data-testid="new-shade-name"
        />
        <input
          type="number"
          value={draft.stock_qty}
          onChange={(e) => setDraft({ ...draft, stock_qty: e.target.value })}
          placeholder="Stock"
          min="0"
          className="w-20 px-2.5 py-1.5 border border-stone-200 rounded-md text-xs"
          data-testid="new-shade-stock"
        />
        <button
          type="button"
          onClick={addShade}
          disabled={!draft.name.trim()}
          className="inline-flex items-center gap-1 bg-rose-600 hover:bg-rose-700 disabled:bg-stone-300 disabled:cursor-not-allowed text-white text-xs font-bold px-3 py-1.5 rounded-md"
          data-testid="add-shade-btn"
        >
          <Plus size={13} /> Add
        </button>
      </div>

      {shades.length > 0 && (
        <p className="text-[10px] text-stone-500 mt-2">
          Total shades: <strong>{shades.length}</strong> · Total stock:{' '}
          <strong>{shades.reduce((s, sh) => s + (parseInt(sh.stock_qty, 10) || 0), 0)}</strong>
        </p>
      )}
    </div>
  );
}
