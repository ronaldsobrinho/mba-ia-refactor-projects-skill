const { AppError } = require('../errors/AppError');

function createCheckoutController({ checkoutService }) {
    return async function checkout(req, res) {
        const { usr: username, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body;

        if (!username || !email || !courseId || !cardNumber) {
            throw new AppError('Bad Request', 400);
        }

        const { enrollmentId } = await checkoutService.checkout({ username, email, password, courseId, cardNumber });
        res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
    };
}

module.exports = { createCheckoutController };
