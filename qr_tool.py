#!/usr/bin/env python3
import argparse
import sys
import os
import qrcode
from PIL import Image, ImageDraw
import cv2

class QRCodeGenerator:
    def __init__(self, version=5, box_size=10, border=4):
        self.version = version
        self.box_size = box_size
        self.border = border
    
    def generate(self, data, output_path, logo_path=None, error_correction='H', fill_color='black', back_color='white'):
        ec_level = {'L': qrcode.constants.ERROR_CORRECT_L,
                   'M': qrcode.constants.ERROR_CORRECT_M,
                   'Q': qrcode.constants.ERROR_CORRECT_Q,
                   'H': qrcode.constants.ERROR_CORRECT_H}.get(error_correction.upper(), qrcode.constants.ERROR_CORRECT_H)
        
        qr = qrcode.QRCode(version=self.version, error_correction=ec_level, box_size=self.box_size, border=self.border)
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color=fill_color, back_color=back_color).convert('RGB')
        
        if logo_path and os.path.exists(logo_path):
            logo = Image.open(logo_path).convert('RGBA')
            qr_width, qr_height = img.size
            logo_size = int(min(qr_width, qr_height) * 0.25)
            logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
            pos_x = (qr_width - logo_size) // 2
            pos_y = (qr_height - logo_size) // 2
            img.paste(logo, (pos_x, pos_y), logo)
        
        img.save(output_path)
        print(f'✅ QR сохранён: {output_path}')
        return True

class QRCodeDecoder:
    def decode(self, image_path):
        if not os.path.exists(image_path):
            print(f'❌ Файл не найден: {image_path}')
            return None
        
        img = cv2.imread(image_path)
        if img is None:
            print(f'❌ Не удалось загрузить: {image_path}')
            return None
        
        detector = cv2.QRCodeDetector()
        data, _, _ = detector.detectAndDecode(img)
        
        if data:
            print(f'\n📝 Данные: {data}')
            return [data]
        else:
            print('❌ QR код не найден')
            return None

def main():
    parser = argparse.ArgumentParser(description='QR Code Tool')
    subparsers = parser.add_subparsers(dest='command')
    
    gen = subparsers.add_parser('generate', help='Создать QR')
    gen.add_argument('-d', '--data', required=True)
    gen.add_argument('-o', '--output', default='qrcode.png')
    gen.add_argument('-l', '--logo')
    gen.add_argument('-e', '--error', default='H')
    gen.add_argument('-c', '--color', default='black')
    gen.add_argument('-b', '--bgcolor', default='white')
    
    dec = subparsers.add_parser('decode', help='Расшифровать QR')
    dec.add_argument('-i', '--input', required=True)
    
    args = parser.parse_args()
    
    if args.command == 'generate':
        gen = QRCodeGenerator()
        gen.generate(args.data, args.output, args.logo, args.error, args.color, args.bgcolor)
    elif args.command == 'decode':
        dec = QRCodeDecoder()
        dec.decode(args.input)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
