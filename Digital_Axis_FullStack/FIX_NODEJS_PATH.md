# Fix: 'npm' is not recognized

## Problem
Node.js is installed but not in your system PATH, so the terminal can't find `npm` or `node` commands.

## Solution Options

### Option 1: Add Node.js to PATH (Permanent Fix) ✅ Recommended

1. **Open System Environment Variables:**
   - Press `Win + R`
   - Type: `sysdm.cpl` and press Enter
   - Click "Advanced" tab
   - Click "Environment Variables" button

2. **Edit PATH variable:**
   - Under "System variables", find and select "Path"
   - Click "Edit"
   - Click "New"
   - Add: `C:\Program Files\nodejs`
   - Click "OK" on all windows

3. **Restart your terminal/PowerShell**
   - Close all terminal windows
   - Open a new terminal
   - Test with: `node --version` and `npm --version`

### Option 2: Use Full Path (Temporary Fix)

Instead of `npm`, use the full path:
```powershell
& "C:\Program Files\nodejs\npm.cmd" run dev
```

Or add to your current session:
```powershell
$env:Path += ";C:\Program Files\nodejs"
npm --version  # Should work now
```

### Option 3: Use the Updated Batch Scripts

I'll create updated batch scripts that use the full path automatically.

## Quick Test

After fixing, test in your terminal:
```powershell
node --version
npm --version
```

Both should show version numbers.



