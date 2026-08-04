# --- ÖZEL HATA VE AKIŞ KONTROL SINIFLARI ---
class ParseError(Exception):
    pass 

class ReturnValue(Exception):
    """Fonksiyonlarda 'dondur' çalıştırıldığında akışı kırmak için özel istisna"""
    def __init__(self, value):
        self.value = value

# --- TOKEN TİPLERİ ---
INTEGER = 'INTEGER'
PLUS = 'PLUS'
MINUS = 'MINUS'
MUL = 'MUL'
DIV = 'DIV'
LPAREN = 'LPAREN'
RPAREN = 'RPAREN'
IDENTIFIER = 'IDENTIFIER' 
ASSIGN = 'ASSIGN'         
EOF = 'EOF'               

LBRACE = 'LBRACE'   # {
RBRACE = 'RBRACE'   # }
LT = 'LT'           # <
GT = 'GT'           # >
EQ = 'EQ'           # ==
COMMA = 'COMMA'     # , (Parametreleri ayırmak için)

KEYWORDS = {
    'degisken': 'DEGISKEN',
    'yazdir': 'YAZDIR',
    'eger': 'EGER',        
    'degilse': 'DEGILSE',
    'dongu': 'DONGU',
    'def': 'DEF',          # YENİ: Fonksiyon tanımlama
    'dondur': 'DONDUR'     # YENİ: Değer döndürme
}

class Token:
    def __init__(self, type, value, line=1, col=1):
        self.type = type
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, Satır:{self.line}, Sütun:{self.col})"

# --- LEXER ---
class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.current_char = self.text[self.pos] if len(self.text) > 0 else None

    def advance(self):
        if self.current_char == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
            
        self.pos += 1
        self.current_char = self.text[self.pos] if self.pos < len(self.text) else None

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def integer(self):
        start_line, start_col = self.line, self.col
        result = ''
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
        return Token(INTEGER, int(result), start_line, start_col)

    def _id(self):
        start_line, start_col = self.line, self.col
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        token_type = KEYWORDS.get(result, IDENTIFIER)
        return Token(token_type, result, start_line, start_col)

    def get_next_token(self):
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
                
            start_line, start_col = self.line, self.col
            
            if self.current_char.isalpha(): return self._id()
            if self.current_char.isdigit(): return self.integer()
            
            if self.current_char == '=':
                self.advance()
                if self.current_char == '=':
                    self.advance()
                    return Token(EQ, '==', start_line, start_col)
                return Token(ASSIGN, '=', start_line, start_col)
            
            if self.current_char == '<':
                self.advance()
                return Token(LT, '<', start_line, start_col)
            if self.current_char == '>':
                self.advance()
                return Token(GT, '>', start_line, start_col)
            if self.current_char == '{':
                self.advance()
                return Token(LBRACE, '{', start_line, start_col)
            if self.current_char == '}':
                self.advance()
                return Token(RBRACE, '}', start_line, start_col)
            
            if self.current_char == '+':
                self.advance()
                return Token(PLUS, '+', start_line, start_col)
            if self.current_char == '-':
                self.advance()
                return Token(MINUS, '-', start_line, start_col)
            if self.current_char == '*':
                self.advance()
                return Token(MUL, '*', start_line, start_col)
            if self.current_char == '/':
                self.advance()
                return Token(DIV, '/', start_line, start_col)
            if self.current_char == '(':
                self.advance()
                return Token(LPAREN, '(', start_line, start_col)
            if self.current_char == ')':
                self.advance()
                return Token(RPAREN, ')', start_line, start_col)
            if self.current_char == ',':
                self.advance()
                return Token(COMMA, ',', start_line, start_col)
                
            print(f"Bilinmeyen Karakter Hatası: {self.current_char} (Satır: {start_line}, Sütun: {start_col})")
            self.advance()
            
        return Token(EOF, None, self.line, self.col)

# --- AST DÜĞÜMLERİ ---
class AST: pass
class BinOp(AST):
    def __init__(self, left, op, right):
        self.left = left; self.token = self.op = op; self.right = right
class Num(AST):
    def __init__(self, token):
        self.token = token; self.value = token.value
class VarDecl(AST):
    def __init__(self, var_node, expr_node):
        self.var_node = var_node; self.expr_node = expr_node
class Assign(AST):
    def __init__(self, var_node, expr_node):
        self.var_node = var_node; self.expr_node = expr_node
class Var(AST):
    def __init__(self, token):
        self.token = token; self.value = token.value
class PrintStmt(AST):
    def __init__(self, expr_node):
        self.expr_node = expr_node
class IfStmt(AST):
    def __init__(self, condition, true_block, false_block):
        self.condition = condition; self.true_block = true_block; self.false_block = false_block
class WhileStmt(AST):
    def __init__(self, condition, block):
        self.condition = condition; self.block = block
# YENİ EKLENEN AST DÜĞÜMLERİ
class FuncDecl(AST):
    def __init__(self, name, params, block):
        self.name = name; self.params = params; self.block = block
class FuncCall(AST):
    def __init__(self, name, args):
        self.name = name; self.args = args
class ReturnStmt(AST):
    def __init__(self, expr_node):
        self.expr_node = expr_node
class Program(AST):
    def __init__(self):
        self.statements = []

# --- PARSER ---
class Parser:
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()
        self.errors = [] 

    def error(self, message="Beklenmeyen sözdizimi"):
        token = self.current_token
        err_msg = f"Hata (Satır: {token.line}, Sütun: {token.col}) -> {message}"
        self.errors.append(err_msg)
        raise ParseError() 

    def synchronize(self):
        self.current_token = self.lexer.get_next_token() 
        while self.current_token.type != EOF:
            # Panic Mode için güvenli limanlara DEF ve DONDUR eklendi
            if self.current_token.type in ('DEGISKEN', 'YAZDIR', 'EGER', 'DONGU', 'DEF', 'DONDUR'):
                break
            self.current_token = self.lexer.get_next_token()

    def eat(self, token_type):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(f"Beklenen: '{token_type}', ancak '{self.current_token.type}' bulundu.")

    def factor(self):
        token = self.current_token
        if token.type == INTEGER:
            self.eat(INTEGER)
            return Num(token)
        elif token.type == LPAREN:
            self.eat(LPAREN)
            node = self.expr() 
            self.eat(RPAREN)
            return node
        elif token.type == IDENTIFIER:
            # Değişken mi yoksa fonksiyon çağrısı mı? (Örn: sayac vs topla(5, 3))
            self.eat(IDENTIFIER)
            if self.current_token.type == LPAREN:
                self.eat(LPAREN)
                args = []
                if self.current_token.type != RPAREN:
                    args.append(self.expr())
                    while self.current_token.type == COMMA:
                        self.eat(COMMA)
                        args.append(self.expr())
                self.eat(RPAREN)
                return FuncCall(token.value, args)
            else:
                return Var(token)
        self.error(f"Geçersiz ifade: '{token.value}'")

    def term(self):
        node = self.factor()
        while self.current_token.type in (MUL, DIV):
            token = self.current_token
            if token.type == MUL: self.eat(MUL)
            elif token.type == DIV: self.eat(DIV)
            node = BinOp(left=node, op=token, right=self.factor())
        return node

    def expr(self):
        node = self.term()
        while self.current_token.type in (PLUS, MINUS):
            token = self.current_token
            if token.type == PLUS: self.eat(PLUS)
            elif token.type == MINUS: self.eat(MINUS)
            node = BinOp(left=node, op=token, right=self.term())
        return node

    def condition(self):
        left = self.expr()
        token = self.current_token
        if token.type in (LT, GT, EQ):
            self.eat(token.type)
            right = self.expr()
            return BinOp(left, token, right)
        return left

    def block(self):
        self.eat(LBRACE)
        statements = []
        while self.current_token.type != RBRACE:
            statements.append(self.statement())
        self.eat(RBRACE)
        return statements

    def statement(self):
        if self.current_token.type == 'DEGISKEN':
            self.eat('DEGISKEN')
            var_node = Var(self.current_token)
            self.eat(IDENTIFIER)
            self.eat(ASSIGN)
            expr_node = self.expr()
            return VarDecl(var_node, expr_node)
            
        elif self.current_token.type == 'DEF':
            self.eat('DEF')
            name = self.current_token.value
            self.eat(IDENTIFIER)
            self.eat(LPAREN)
            params = []
            if self.current_token.type == IDENTIFIER:
                params.append(self.current_token.value)
                self.eat(IDENTIFIER)
                while self.current_token.type == COMMA:
                    self.eat(COMMA)
                    params.append(self.current_token.value)
                    self.eat(IDENTIFIER)
            self.eat(RPAREN)
            block = self.block()
            return FuncDecl(name, params, block)
            
        elif self.current_token.type == 'DONDUR':
            self.eat('DONDUR')
            expr_node = self.expr()
            return ReturnStmt(expr_node)
        
        elif self.current_token.type == IDENTIFIER:
            # Bağımsız bir atama mı, yoksa dönen değeri olmayan bir fonksiyon çağrısı mı?
            id_name = self.current_token.value
            id_token = self.current_token
            self.eat(IDENTIFIER)
            if self.current_token.type == ASSIGN:
                self.eat(ASSIGN)
                expr_node = self.expr()
                return Assign(Var(id_token), expr_node)
            elif self.current_token.type == LPAREN:
                self.eat(LPAREN)
                args = []
                if self.current_token.type != RPAREN:
                    args.append(self.expr())
                    while self.current_token.type == COMMA:
                        self.eat(COMMA)
                        args.append(self.expr())
                self.eat(RPAREN)
                return FuncCall(id_name, args)
            else:
                self.error("Beklenmeyen atama veya komut")

        elif self.current_token.type == 'YAZDIR':
            self.eat('YAZDIR')
            self.eat(LPAREN)
            expr_node = self.expr()
            self.eat(RPAREN)
            return PrintStmt(expr_node)
            
        elif self.current_token.type == 'EGER':
            self.eat('EGER')
            self.eat(LPAREN)
            cond_node = self.condition()
            self.eat(RPAREN)
            true_block = self.block()
            false_block = None
            if self.current_token.type == 'DEGILSE':
                self.eat('DEGILSE')
                false_block = self.block()
            return IfStmt(cond_node, true_block, false_block)
            
        elif self.current_token.type == 'DONGU':
            self.eat('DONGU')
            self.eat(LPAREN)
            cond_node = self.condition()
            self.eat(RPAREN)
            block = self.block()
            return WhileStmt(cond_node, block)
            
        self.error(f"Beklenmeyen komut: '{self.current_token.value}'")

    def parse(self):
        program_node = Program()
        while self.current_token.type != EOF:
            try:
                stmt = self.statement()
                if stmt: program_node.statements.append(stmt)
            except ParseError:
                self.synchronize()
        return program_node

# --- HAFIZA (CALL STACK) BİLEŞENLERİ ---
class ActivationRecord:
    def __init__(self, name):
        self.name = name
        self.members = {}

class CallStack:
    def __init__(self):
        self.records = []
    def push(self, ar): self.records.append(ar)
    def pop(self): return self.records.pop()
    def peek(self): return self.records[-1]

# --- INTERPRETER ---
class Interpreter:
    def __init__(self, parser):
        self.parser = parser
        self.call_stack = CallStack()
        self.functions = {} # Global kapsamdaki fonksiyon tanımları

    def visit(self, node):
        method_name = 'visit_' + type(node).__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f'Ziyaretçi bulunamadı: {type(node).__name__}')

    def visit_Program(self, node):
        for stmt in node.statements: self.visit(stmt)

    def visit_BinOp(self, node):
        if node.op.type == PLUS: return self.visit(node.left) + self.visit(node.right)
        elif node.op.type == MINUS: return self.visit(node.left) - self.visit(node.right)
        elif node.op.type == MUL: return self.visit(node.left) * self.visit(node.right)
        elif node.op.type == DIV: return self.visit(node.left) / self.visit(node.right)
        elif node.op.type == LT: return self.visit(node.left) < self.visit(node.right)
        elif node.op.type == GT: return self.visit(node.left) > self.visit(node.right)
        elif node.op.type == EQ: return self.visit(node.left) == self.visit(node.right)

    def visit_Num(self, node): return node.value

    # DEĞİŞTİ: Değişkenler artık Global'de değil, Call Stack'in tepesinde tutuluyor
    def visit_VarDecl(self, node):
        val = self.visit(node.expr_node)
        self.call_stack.peek().members[node.var_node.value] = val
        
    def visit_Assign(self, node):
        var_name = node.var_node.value
        ar = self.call_stack.peek()
        if var_name not in ar.members:
            raise Exception(f"Çalışma Zamanı Hatası: '{var_name}' bu kapsamda tanımlı değil!")
        ar.members[var_name] = self.visit(node.expr_node)

    def visit_Var(self, node):
        var_name = node.value
        ar = self.call_stack.peek()
        if var_name not in ar.members:
            raise Exception(f"Çalışma Zamanı Hatası: '{var_name}' tanımlanmadı!")
        return ar.members[var_name]

    def visit_PrintStmt(self, node):
        print(f">> ÇIKTI: {self.visit(node.expr_node)}")
        
    def visit_IfStmt(self, node):
        if self.visit(node.condition):
            for stmt in node.true_block: self.visit(stmt)
        elif node.false_block is not None:
            for stmt in node.false_block: self.visit(stmt)

    def visit_WhileStmt(self, node):
        while self.visit(node.condition):
            for stmt in node.block: self.visit(stmt)

    # --- YENİ EKLENEN FONKSİYON YÖNETİM METOTLARI ---
    def visit_FuncDecl(self, node):
        self.functions[node.name] = node

    def visit_FuncCall(self, node):
        if node.name not in self.functions:
            raise Exception(f"Tanımsız fonksiyon çağrısı: '{node.name}'")
            
        func_node = self.functions[node.name]
        
        if len(node.args) != len(func_node.params):
            raise Exception(f"'{node.name}' {len(func_node.params)} argüman bekliyor, {len(node.args)} verildi.")
            
        # Argümanları aktif (mevcut) kapsamda değerlendir
        evaluated_args = [self.visit(arg) for arg in node.args]
        
        # Çağrılan fonksiyon için YENİ bir hafıza kaydı oluştur
        ar = ActivationRecord(node.name)
        for param_name, arg_val in zip(func_node.params, evaluated_args):
            ar.members[param_name] = arg_val
            
        # Yeni hafızayı yığıta ekle (Stack Push)
        self.call_stack.push(ar)
        
        return_value = None
        try:
            for stmt in func_node.block:
                self.visit(stmt)
        except ReturnValue as ret:
            # 'dondur' komutu çalıştı!
            return_value = ret.value
            
        # İşlem bittiğinde yerel hafızayı sil (Stack Pop)
        self.call_stack.pop()
        return return_value

    def visit_ReturnStmt(self, node):
        val = self.visit(node.expr_node)
        # Sadece akışı kırmak için ReturnValue isimli hata sınıfını kullanıyoruz
        raise ReturnValue(val)

    def interpret(self):
        tree = self.parser.parse()
        
        if len(self.parser.errors) > 0:
            print("DERLEME BAŞARISIZ! Aşağıdaki hatalar bulundu:")
            for err in self.parser.errors:
                print(f" - {err}")
            return
            
        if tree is None: return ''
        
        # Program başladığında 'main' adında global bir başlangıç hafızası yaratılır
        self.call_stack.push(ActivationRecord("main"))
        result = self.visit(tree)
        self.call_stack.pop()
        return result

# --- TEST KODU ---
if __name__ == '__main__':
    # Gelişmiş Test: Kendi kendini çağıran (Recursive) Fonksiyon ve Stack yönetimi
    kod = """
    def topla(a, b) {
        dondur a + b
    }
    
    def faktoryel(n) {
        eger (n == 1) {
            dondur 1
        }
        dondur n * faktoryel(n - 1)
    }
    
    degisken sonuc1 = topla(10, 5)
    yazdir(sonuc1)
    
    degisken sonuc2 = faktoryel(5)
    yazdir(sonuc2)
    """
    
    print("Çalıştırılan Kod:")
    print(kod)
    print("-" * 20)
    
    lexer = Lexer(kod)
    parser = Parser(lexer)
    interpreter = Interpreter(parser)
    interpreter.interpret()