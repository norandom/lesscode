(set-logic QF_BV)
(define-sort U () (_ BitVec 64))
(define-fun original ((x U)) U
  (bvadd (bvand (bvlshr x (_ bv24 64)) (_ bv255 64))
         (bvand (bvlshr x (_ bv8 64)) (_ bv65280 64))
         (bvshl (bvand x (_ bv65280 64)) (_ bv8 64))
         (bvshl (bvand x (_ bv255 64)) (_ bv24 64))))
(define-fun swap ((x (_ BitVec 32))) U
  (concat #x00000000 ((_ extract 7 0) x) ((_ extract 15 8) x)
          ((_ extract 23 16) x) ((_ extract 31 24) x)))
(define-fun clean ((x U)) U (swap ((_ extract 31 0) x)))
(define-fun adverse ((x U)) U (swap (concat #x0000 ((_ extract 15 0) x))))
