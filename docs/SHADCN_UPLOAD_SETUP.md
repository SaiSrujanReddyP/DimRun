# Shadcn UI Upload Component Setup

## ✅ Changes Made

### 1. Created Shadcn-Style Components

**New Files**:
- `frontend/src/lib/utils.ts` - Utility function for className merging
- `frontend/src/components/ui/button.tsx` - Reusable Button component
- Updated `frontend/src/components/FileUpload.tsx` - Improved upload component

### 2. Updated FileUpload Component

**Features**:
- ✅ **Upload Button** - "📁 Choose File" button for manual file selection
- ✅ **X Icon Remove** - Clean X icon to remove selected file
- ✅ **Drag & Drop** - Still supports drag and drop
- ✅ **File Preview** - Shows file info with icon when selected
- ✅ **Better UX** - Cleaner, more professional design

### 3. Updated Dependencies

**Added to `package.json`**:
```json
"clsx": "^2.1.0",
"tailwind-merge": "^2.2.1"
```

---

## 🚀 Installation

### Step 1: Install Dependencies

```bash
cd frontend
npm install clsx tailwind-merge
```

### Step 2: Restart Development Server

```bash
npm run dev
```

---

## 🎨 New UI Design

### Before File Selection

```
┌─────────────────────────────────────┐
│         [Upload Icon]               │
│                                     │
│   Drag and drop a ZIP file here    │
│                                     │
│              or                     │
│                                     │
│       [📁 Choose File]              │
│                                     │
│   ZIP files containing images only  │
└─────────────────────────────────────┘
```

### After File Selection

```
┌─────────────────────────────────────┐
│  [📄] dataset.zip                [X]│
│       125.45 MB                     │
└─────────────────────────────────────┘
```

---

## 🎯 Component Features

### Button Component (`ui/button.tsx`)

**Variants**:
- `default` - Blue primary button
- `destructive` - Red danger button
- `outline` - Outlined button
- `secondary` - Gray secondary button
- `ghost` - Transparent hover button
- `link` - Link-style button

**Sizes**:
- `default` - Standard size
- `sm` - Small
- `lg` - Large
- `icon` - Square icon button

**Usage**:
```tsx
import { Button } from '@/components/ui/button'

<Button variant="default" size="default">
  Click Me
</Button>

<Button variant="ghost" size="icon">
  <XIcon />
</Button>
```

### FileUpload Component

**Props**:
```tsx
interface FileUploadProps {
  onFileSelect: (file: File) => void
  onFileRemove?: () => void
  selectedFile?: File | null
  disabled?: boolean
}
```

**Features**:
1. **Drag & Drop** - Drop files anywhere in the zone
2. **Click to Upload** - Click "Choose File" button
3. **File Preview** - Shows file name and size
4. **Remove Button** - X icon to remove file
5. **Disabled State** - Grays out when disabled
6. **Visual Feedback** - Highlights on drag over

---

## 💡 Usage Examples

### Basic Usage

```tsx
import FileUpload from '@/components/FileUpload'

const [file, setFile] = useState<File | null>(null)

<FileUpload
  onFileSelect={setFile}
  onFileRemove={() => setFile(null)}
  selectedFile={file}
  disabled={false}
/>
```

### With Connection Check

```tsx
<FileUpload
  onFileSelect={handleFileSelect}
  onFileRemove={handleFileRemove}
  selectedFile={selectedFile}
  disabled={isRunning || !isConnected}
/>
```

---

## 🎨 Styling

### Colors

**Upload Zone**:
- Border: `border-gray-300`
- Background: `bg-gray-50`
- Hover: `border-gray-400`
- Active Drag: `border-blue-500 bg-blue-50`

**Selected File**:
- Border: `border-green-500`
- Background: `bg-green-50`
- Text: `text-green-900`
- Icon: `text-green-600`

**Remove Button**:
- Default: `ghost` variant
- Hover: `hover:bg-red-100 hover:text-red-600`
- Icon: X (close) icon

### Icons

**Upload Icon** (SVG):
- Size: `h-12 w-12`
- Color: `text-gray-400`
- Type: Document/upload icon

**File Icon** (SVG):
- Size: `h-10 w-10`
- Color: `text-green-600`
- Type: Document icon

**Remove Icon** (SVG):
- Size: `h-5 w-5`
- Type: X (close) icon

---

## 🔧 Customization

### Change Button Text

```tsx
<Button onClick={handleUploadClick}>
  📤 Upload File  {/* Change this */}
</Button>
```

### Change Colors

```tsx
// In FileUpload.tsx
className="border-green-500 bg-green-50"  // Selected file
className="border-blue-500 bg-blue-50"    // Drag active
```

### Add More File Types

```tsx
accept: {
  'application/zip': ['.zip'],
  'application/x-tar': ['.tar', '.tar.gz']  // Add more
}
```

---

## 🧪 Testing

### Test Upload Button

1. **Click "Choose File"**:
   - File picker opens
   - Select a ZIP file
   - File appears with info

2. **Drag & Drop**:
   - Drag ZIP file over zone
   - Zone highlights blue
   - Drop file
   - File appears with info

3. **Remove File**:
   - Click X icon
   - File info disappears
   - Upload zone reappears

### Test States

1. **Disabled State**:
   - Set `disabled={true}`
   - Button grayed out
   - Can't upload or remove

2. **With File**:
   - Upload a file
   - See file name and size
   - X icon appears

3. **Without File**:
   - No file selected
   - Upload zone visible
   - "Choose File" button visible

---

## 📦 File Structure

```
frontend/
├── src/
│   ├── lib/
│   │   └── utils.ts              # NEW: Utility functions
│   ├── components/
│   │   ├── ui/
│   │   │   └── button.tsx        # NEW: Button component
│   │   └── FileUpload.tsx        # UPDATED: Upload component
│   └── app/
│       └── dashboard/
│           └── page.tsx           # UPDATED: Uses new props
└── package.json                   # UPDATED: Added dependencies
```

---

## 🎉 Benefits

### User Experience
- ✅ **Clearer Actions** - Explicit "Choose File" button
- ✅ **Better Feedback** - Visual file preview with icon
- ✅ **Easy Removal** - Clean X icon (universal remove symbol)
- ✅ **Professional Look** - Shadcn-style design
- ✅ **Consistent UI** - Reusable Button component

### Developer Experience
- ✅ **Reusable Components** - Button can be used anywhere
- ✅ **Type Safe** - Full TypeScript support
- ✅ **Customizable** - Easy to modify styles
- ✅ **Maintainable** - Clean component structure
- ✅ **Scalable** - Can add more UI components

---

## 🚀 Next Steps

### Install and Test

```bash
# 1. Install dependencies
cd frontend
npm install

# 2. Start dev server
npm run dev

# 3. Test in browser
# - Go to http://localhost:3000/dashboard
# - Try uploading a file
# - Try removing a file
```

### Add More Shadcn Components

You can now easily add more components:

```tsx
// Card component
import { Card } from '@/components/ui/card'

// Badge component
import { Badge } from '@/components/ui/badge'

// Alert component
import { Alert } from '@/components/ui/alert'
```

---

## 📚 Resources

- **Shadcn UI**: https://ui.shadcn.com/
- **Tailwind CSS**: https://tailwindcss.com/
- **React Dropzone**: https://react-dropzone.js.org/

---

**Your upload component is now using Shadcn-style UI with a proper upload button and X icon for removal!** 🎨✨
