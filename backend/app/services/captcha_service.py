"""
验证码生成服务
"""
import io
import base64
import random
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont
import uuid

from app.core.redis import RedisUtil


class CaptchaService:
    """验证码服务"""

    def __init__(self):
        self.width = 160
        self.height = 60
        self.font_size = 36
        self.char_count = 4
        self.expire_time = 300  # 5分钟过期

    def generate_captcha_text(self) -> str:
        """生成验证码文本"""
        # 排除容易混淆的字符
        chars = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ'
        return ''.join(random.choices(chars, k=self.char_count))

    def create_captcha_image(self, text: str) -> str:
        """创建验证码图片并返回base64编码"""
        try:
            # 创建图片
            image = Image.new('RGB', (self.width, self.height), color='white')
            draw = ImageDraw.Draw(image)

            # 添加背景噪点
            self._add_noise(draw)

            # 绘制验证码文字
            self._draw_text(draw, text)

            # 添加干扰线
            self._add_lines(draw)

            # 转换为base64
            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            image_base64 = base64.b64encode(buffer.getvalue()).decode()

            return f"data:image/png;base64,{image_base64}"

        except Exception as e:
            print(f"生成验证码图片失败: {e}")
            # 返回一个简单的验证码图片
            return self._create_simple_captcha(text)

    def _add_noise(self, draw: ImageDraw.Draw):
        """添加背景噪点"""
        # 根据图片大小调整噪点数量
        noise_count = int((self.width * self.height) / 40)  # 大约每40像素一个噪点
        for _ in range(noise_count):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            draw.point((x, y), fill=self._random_color())

    def _draw_text(self, draw: ImageDraw.Draw, text: str):
        """绘制验证码文字"""
        font = self._get_font()

        # 计算文字位置，确保字体足够大
        char_width = self.width // len(text)

        for i, char in enumerate(text):
            # 计算字符位置，确保在图片范围内
            x = char_width * i + random.randint(5, 15)
            y = random.randint(5, 15)
            color = self._random_color()

            # 绘制文字
            if font:
                draw.text((x, y), char, font=font, fill=color)
            else:
                # 备用方案：使用默认字体但多次绘制增加粗细
                for dx in range(3):
                    for dy in range(3):
                        draw.text((x + dx, y + dy), char, fill=color)

    def _get_font(self):
        """获取字体，优先使用系统字体"""
        font_paths = [
            # Linux 系统字体
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            # Ubuntu 字体
            "/usr/share/fonts/truetype/ubuntu/Ubuntu-Bold.ttf",
            # CentOS/RHEL 字体
            "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
            # Windows 字体
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf",
            # macOS 字体
            "/System/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]

        # 尝试加载系统字体
        for font_path in font_paths:
            try:
                font = ImageFont.truetype(font_path, self.font_size)
                print(f"成功加载字体: {font_path}")
                return font
            except (OSError, IOError):
                continue

        # 尝试加载默认字体的不同变体
        try:
            # 尝试使用 PIL 的默认字体但指定大小
            font = ImageFont.load_default()
            print("使用PIL默认字体")
            return font
        except:
            pass

        print("警告: 无法加载任何字体，将使用备用绘制方案")
        return None

    def _add_lines(self, draw: ImageDraw.Draw):
        """添加干扰线"""
        for _ in range(4):  # 增加干扰线数量
            start = (random.randint(0, self.width), random.randint(0, self.height))
            end = (random.randint(0, self.width), random.randint(0, self.height))
            draw.line([start, end], fill=self._random_color(), width=2)  # 增加线条粗细

    def _random_color(self) -> Tuple[int, int, int]:
        """生成随机颜色"""
        return (
            random.randint(0, 150),
            random.randint(0, 150),
            random.randint(0, 150)
        )

    def _create_simple_captcha(self, text: str) -> str:
        """创建简单的验证码图片（备用方案）"""
        try:
            image = Image.new('RGB', (self.width, self.height), color='white')
            draw = ImageDraw.Draw(image)

            # 添加背景色
            draw.rectangle([0, 0, self.width, self.height], fill='#f8f9fa')

            # 绘制字符，使用更大的尺寸和更粗的线条
            char_width = self.width // len(text)

            for i, char in enumerate(text):
                x = char_width * i + 15
                y = 15

                # 使用多层绘制创建粗体效果
                color = (random.randint(50, 150), random.randint(50, 150), random.randint(50, 150))

                # 绘制多层文字创建粗体效果
                for dx in range(4):
                    for dy in range(4):
                        draw.text((x + dx, y + dy), char, fill=color)

                # 添加字符边框
                self._draw_char_border(draw, char, x, y, color)

            # 添加一些干扰线
            for _ in range(3):
                start = (random.randint(0, self.width), random.randint(0, self.height))
                end = (random.randint(0, self.width), random.randint(0, self.height))
                color = (random.randint(100, 200), random.randint(100, 200), random.randint(100, 200))
                draw.line([start, end], fill=color, width=2)

            # 转换为base64
            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            image_base64 = base64.b64encode(buffer.getvalue()).decode()

            return f"data:image/png;base64,{image_base64}"

        except Exception as e:
            print(f"创建简单验证码失败: {e}")
            # 最后的备用方案：返回一个固定的base64图片
            return self._create_fallback_captcha(text)

    def _draw_char_border(self, draw: ImageDraw.Draw, char: str, x: int, y: int, color):
        """绘制字符边框增强可读性"""
        # 绘制字符的轮廓
        offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        border_color = (min(255, color[0] + 50), min(255, color[1] + 50), min(255, color[2] + 50))

        for dx, dy in offsets:
            draw.text((x + dx, y + dy), char, fill=border_color)

    def _create_fallback_captcha(self, text: str) -> str:
        """创建最终备用验证码"""
        try:
            # 创建一个简单的彩色块验证码
            image = Image.new('RGB', (self.width, self.height), color='white')
            draw = ImageDraw.Draw(image)

            # 为每个字符绘制彩色块
            char_width = self.width // len(text)
            colors = [(255, 100, 100), (100, 255, 100), (100, 100, 255), (255, 255, 100)]

            for i, char in enumerate(text):
                x = char_width * i + 10
                y = 10
                color = colors[i % len(colors)]

                # 绘制彩色背景块
                draw.rectangle([x, y, x + char_width - 5, y + 40], fill=color)

                # 绘制大号字符
                text_color = (255, 255, 255) if sum(color) < 400 else (0, 0, 0)
                for dx in range(3):
                    for dy in range(3):
                        draw.text((x + 8 + dx, y + 8 + dy), char, fill=text_color)

            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            image_base64 = base64.b64encode(buffer.getvalue()).decode()

            return f"data:image/png;base64,{image_base64}"

        except Exception as e:
            print(f"创建备用验证码失败: {e}")
            # 返回一个基本的文本验证码
            return f"data:text/plain;base64,{base64.b64encode(text.encode()).decode()}"

    def generate_captcha(self) -> Tuple[str, str]:
        """生成验证码"""
        # 生成验证码ID和文本
        captcha_id = str(uuid.uuid4())
        captcha_text = self.generate_captcha_text()

        # 将验证码文本存储到Redis
        try:
            cache_key = f"captcha:{captcha_id}"
            RedisUtil.set(cache_key, captcha_text.lower(), ex=self.expire_time)
        except Exception as e:
            print(f"验证码缓存失败: {e}")

        # 生成验证码图片
        captcha_image = self.create_captcha_image(captcha_text)

        return captcha_id, captcha_image

    def verify_captcha(self, captcha_id: str, user_input: str) -> bool:
        """验证验证码"""
        try:
            cache_key = f"captcha:{captcha_id}"
            stored_text = RedisUtil.get(cache_key)

            if not stored_text:
                return False

            # 不区分大小写比较
            is_valid = stored_text.lower() == user_input.lower()

            if is_valid:
                # 验证成功后删除验证码
                RedisUtil.delete(cache_key)

            return is_valid

        except Exception as e:
            print(f"验证码验证异常: {e}")
            return False


# 全局验证码服务实例
captcha_service = CaptchaService()