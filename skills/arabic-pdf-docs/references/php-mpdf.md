# Arabic PDF in PHP with mPDF

mPDF is pure PHP: it has a built-in OTL (OpenType layout) shaper and bidi, and it works on cPanel shared hosting with no system packages. Use it in place of FPDF/TCPDF for Arabic.

## Install

```bash
composer require mpdf/mpdf
```

No SSH or Composer on the server? Run the same command locally, then upload the `vendor/` folder with the project. PHP ≥ 7.4 is needed, with the `mbstring` and `gd` extensions (both are usually on by default in cPanel → *Select PHP Version*).

## Minimal working example

```php
<?php
require __DIR__ . '/vendor/autoload.php';

$defaultConfig     = (new Mpdf\Config\ConfigVariables())->getDefaults();
$defaultFontConfig = (new Mpdf\Config\FontVariables())->getDefaults();

$mpdf = new \Mpdf\Mpdf([
    'mode'             => 'utf-8',
    'format'           => 'A4',
    'directionality'   => 'rtl',          // whole document RTL
    'autoScriptToLang' => true,           // detect Arabic runs
    'autoLangToFont'   => true,           // pick a font that has the glyphs
    'tempDir'          => __DIR__ . '/tmp', // MUST be writable on shared hosting
    'fontDir'          => array_merge($defaultConfig['fontDir'], [__DIR__ . '/fonts']),
    'fontdata'         => $defaultFontConfig['fontdata'] + [
        'amiri' => [
            'R'      => 'Amiri-Regular.ttf',
            'B'      => 'Amiri-Bold.ttf',
            'useOTL' => 0xFF,   // enable OpenType shaping - REQUIRED for Arabic
            'useKashida' => 75, // allow kashida justification
        ],
    ],
    'default_font' => 'amiri',
]);

$html = file_get_contents(__DIR__ . '/invoice.html'); // same RTL HTML as the template
$mpdf->WriteHTML($html);
$mpdf->Output('invoice.pdf', \Mpdf\Output\Destination::INLINE); // or DOWNLOAD / FILE
```

Copy the fonts from `scripts/get_fonts.py` into `fonts/` next to the script.

## mPDF-specific rules

- `useOTL => 0xFF` is what turns on proper shaping. Without it, letters can come out disconnected or ligatures can be missing.
- mPDF supports a **subset of CSS**: no flexbox or grid. Lay out headers with `<table>` instead. `float` works for simple cases.
- Logical properties such as `margin-inline-start` are **not** supported. Use `margin-right` and remember that in RTL the right side is the start.
- Put `dir="rtl"` on `<html>` or `<body>`, and `dir="ltr"` on spans that hold phone numbers or codes.
- Large fonts make PDFs bigger. mPDF subsets fonts by default (`'useSubstitutions' => false` keeps it fast).
- Error `Temporary files directory ... is not writable`: create `tmp/` and give it permissions 755 (or 775).
- Memory errors on big reports: `ini_set('memory_limit', '256M');` and write in chunks with several `WriteHTML()` calls.

## Do not use

- **FPDF**: no Unicode and no shaping. Arabic cannot work without hacks.
- **TCPDF**: it can render Arabic (`$pdf->setRTL(true)` + the `aealarabiya` or `dejavusans` font), but shaping is limited and the project is in maintenance mode. Prefer mPDF.
- **dompdf**: has no Arabic shaping. The letters come out disconnected.
