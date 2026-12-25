const { AppError } = require('../middlewares/errorHandler');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_PATTERN = /^\d{13,19}$/;
const DIGITS_PATTERN = /^\d+$/;

const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const isString = (value) => typeof value === 'string';
const isText = (value) => isString(value) && value.trim() !== '';
const isEmail = (value) => isString(value) && EMAIL_PATTERN.test(value);
const isCardNumber = (value) => isString(value) && CARD_PATTERN.test(value);
const isId = (value) => Number.isSafeInteger(value) && value > 0;

function assertValid(condition) {
    if (!condition) throw new AppError('Bad Request', 400);
}

function parseLogin(body) {
    assertValid(isObject(body));
    const { eml: email, pwd: password } = body;
    assertValid(isEmail(email) && isString(password) && password !== '');
    return { email, password };
}

function parseCheckout(body) {
    assertValid(isObject(body));
    const { usr: userName, eml: email, pwd: password, c_id: courseId, card: cardNumber } = body;
    assertValid(isText(userName) && isEmail(email) && isId(courseId) && isCardNumber(cardNumber));
    // Senha ausente passa: o serviço distingue usuário novo (400) de existente (401).
    assertValid(password === undefined || isString(password));
    return { userName, email, password, courseId, cardNumber };
}

// Number() aceita "0x1" e "1e0", por isso o formato é conferido antes da conversão.
function parseUserId(value) {
    assertValid(DIGITS_PATTERN.test(value));
    const id = Number(value);
    assertValid(isId(id));
    return id;
}

module.exports = { parseLogin, parseCheckout, parseUserId };
